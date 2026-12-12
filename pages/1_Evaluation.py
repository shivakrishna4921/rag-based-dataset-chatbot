"""Evaluation page: retrieval accuracy + answer quality on the test questions."""
import os

import pandas as pd
import streamlit as st

from evaluate import TESTS
from rag.llm import NOT_FOUND
from rag.pipeline import RAGChatbot

st.set_page_config(page_title="Evaluation", page_icon="📊")
st.title("📊 Evaluation")
st.caption("Retrieval accuracy (is the right record in the top-k?) and "
           "answer quality (is the answer correct and grounded?).")

# Which dataset record should be retrieved for each answerable test question.
EXPECTED_RECORD = {
    "What is the annual tuition fee for B.Tech?": "annual tuition fee for B.Tech",
    "What is the minimum attendance requirement?": "minimum attendance",
    "What are the library timings?": "library timings",
    "What is the hostel fee for a double sharing room?": "hostel fee",
    "Which companies visit for campus recruitment?": "companies visit",
    "How much money do I need to pay each year for the MCA course?": "annual tuition fee for MCA",
    "Until when can I submit my admission application?": "last date to apply",
    "How many books can a postgrad take home?": "How many books",
    "What happens if I fail a subject and want to retake it?": "backlog or re-exam",
    "Is there a swimming pool at the college?": "sports facilities",
}

with st.sidebar:
    st.header("Settings")
    provider = st.selectbox("LLM provider", ["groq", "ollama"])
    model = st.text_input("Model", "openai/gpt-oss-120b" if provider == "groq" else "llama3.2")
    k = st.slider("Top-k records", 1, 8, 4)
    if provider == "groq" and not os.getenv("GROQ_API_KEY"):
        key = st.text_input("GROQ_API_KEY", type="password")
        if key:
            os.environ["GROQ_API_KEY"] = key


@st.cache_resource(show_spinner="Building vector index...")
def get_bot(path):
    return RAGChatbot(path)


def clean(text):
    return text.replace("\n", " ").replace("\u202f", " ").replace("\u00a0", " ")


def run_eval(bot):
    rows = []
    progress = st.progress(0.0, text="Running tests...")
    for i, (kind, q, expect) in enumerate(TESTS, 1):
        try:
            res = bot.ask(q, k=k, provider=provider, model=model)
            ans = clean(res["answer"])
            refused = NOT_FOUND.lower() in ans.lower()
            if expect is None:
                correct = refused
            else:
                correct = (not refused) and all(e.lower() in ans.lower() for e in expect)
            if q in EXPECTED_RECORD:
                want = EXPECTED_RECORD[q].lower()
                ranks = [n for n, s in enumerate(res["sources"], 1) if want in s["question"].lower()]
                hit, rank = bool(ranks), (ranks[0] if ranks else None)
            else:
                hit, rank = None, None
            top = res["sources"][0] if res["sources"] else None
            rows.append({"Type": kind, "Question": q, "Answer": ans,
                         "Top record": f"{top['question']} ({top['score']:.2f})" if top else "-",
                         "Retrieval hit": hit, "Rank": rank, "Answer correct": correct})
        except Exception as e:
            rows.append({"Type": kind, "Question": q, "Answer": f"ERROR: {e}", "Top record": "-",
                         "Retrieval hit": None, "Rank": None, "Answer correct": False})
        progress.progress(i / len(TESTS), text=f"Test {i}/{len(TESTS)}")
    progress.empty()
    return pd.DataFrame(rows)


if st.button("Run evaluation", type="primary"):
    st.session_state.eval_df = run_eval(get_bot("data/college_faq.csv"))

df = st.session_state.get("eval_df")
if df is None:
    st.info("Click **Run evaluation** to test the chatbot on 14 questions "
            "(5 factual, 5 paraphrased, 4 out-of-dataset).")
else:
    answerable = df[df["Retrieval hit"].notna()]
    oos = df[df["Type"] == "out-of-dataset"]
    c1, c2, c3 = st.columns(3)
    c1.metric(f"Retrieval hit rate (top-{k})", f"{int(answerable['Retrieval hit'].sum())}/{len(answerable)}")
    c2.metric("Answer accuracy", f"{int(df['Answer correct'].sum())}/{len(df)}")
    c3.metric("Correct refusals", f"{int(oos['Answer correct'].sum())}/{len(oos)}")

    st.subheader("Accuracy by question type")
    by_type = df.groupby("Type")["Answer correct"].mean().mul(100).round(0).rename("Correct %")
    st.bar_chart(by_type)

    st.subheader("Detailed results")
    st.dataframe(df, use_container_width=True, hide_index=True)