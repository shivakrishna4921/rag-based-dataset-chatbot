"""Streamlit chat UI.  Run:  streamlit run app.py"""
import hashlib
import os
from pathlib import Path

import streamlit as st
from rag.pipeline import RAGChatbot

st.set_page_config(page_title="College FAQ RAG Chatbot", page_icon="🎓")
st.title("🎓 College FAQ Chatbot")
st.caption("Answers come only from the supplied dataset (RAG: Sentence-Transformers + FAISS + LLM).")

with st.sidebar:
    st.header("Settings")
    provider = st.selectbox("LLM provider", ["groq", "ollama"])
    model = st.text_input("Model", "openai/gpt-oss-120b" if provider == "groq" else "llama3.2")
    if provider == "groq" and not os.getenv("GROQ_API_KEY"):
        key = st.text_input("GROQ_API_KEY", type="password")
        if key:
            os.environ["GROQ_API_KEY"] = key
    k = st.slider("Top-k records", 1, 8, 4)
    show_sources = st.checkbox("Show retrieved sources", True)
    up = st.file_uploader("Upload your own dataset (CSV/JSON with question,answer columns)", type=["csv", "json"])
    if st.button("Clear chat"):
        st.session_state.history = []


@st.cache_resource(show_spinner="Building vector index...")
def get_bot(content_hash, _path):
    return RAGChatbot(_path)


path = "data/college_faq.csv"
if up is not None:
    content = up.getvalue()
    content_hash = hashlib.sha256(content).hexdigest()
    extension = Path(up.name).suffix.lower()
    if extension not in {".csv", ".json"}:
        st.error("Upload a CSV or JSON dataset.")
        st.stop()
    path = os.path.join("data", "uploads", f"{content_hash}{extension}")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(content)
else:
    with open(path, "rb") as f:
        content_hash = hashlib.sha256(f.read()).hexdigest()

try:
    bot = get_bot(content_hash, path)
except ValueError as e:
    st.error(str(e))
    st.stop()
st.sidebar.write(f"Records indexed: **{len(bot.docs)}**")

st.session_state.setdefault("history", [])
for m in st.session_state.history:
    with st.chat_message(m["role"]):
        st.write(m["content"])
        if m.get("sources") and show_sources:
            with st.expander("Sources"):
                for s in m["sources"]:
                    st.markdown(f"**{s['question']}** (score {s['score']:.2f})  \n{s['answer']}")

if q := st.chat_input("Ask a question about the college..."):
    st.session_state.history.append({"role": "user", "content": q})
    with st.chat_message("user"):
        st.write(q)
    with st.chat_message("assistant"):
        try:
            res = bot.ask(q, k=k, provider=provider, model=model)
            st.write(res["answer"])
        except Exception as e:
            res = {
                "answer": "Something went wrong while generating the answer. Check your API key and model name.",
                "sources": [],
            }
            st.error(res["answer"])
            with st.expander("Details"):
                st.text(str(e))
        if show_sources and res["sources"]:
            with st.expander("Sources"):
                for s in res["sources"]:
                    st.markdown(f"**{s['question']}** (score {s['score']:.2f})  \n{s['answer']}")
    st.session_state.history.append({"role": "assistant", "content": res["answer"], "sources": res["sources"]})
