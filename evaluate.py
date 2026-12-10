"""Step 9: run test questions, record results to TEST_REPORT.md.
Usage:  python evaluate.py [--provider groq|ollama] [--model NAME]
Needs GROQ_API_KEY (or a running Ollama) and internet for the first model download."""
import argparse
from rag.pipeline import RAGChatbot
from rag.llm import NOT_FOUND

# (type, question, expected keyword(s) that must appear in a correct answer; None = must refuse)
TESTS = [
    ("factual", "What is the annual tuition fee for B.Tech?", ["1,20,000"]),
    ("factual", "What is the minimum attendance requirement?", ["75"]),
    ("factual", "What are the library timings?", ["8:00 AM", "8:00 PM"]),
    ("factual", "What is the hostel fee for a double sharing room?", ["60,000"]),
    ("factual", "Which companies visit for campus recruitment?", ["TCS", "Infosys"]),
    ("paraphrased", "How much money do I need to pay each year for the MCA course?", ["90,000"]),
    ("paraphrased", "Until when can I submit my admission application?", ["30", "June"]),
    ("paraphrased", "How many books can a postgrad take home?", ["5"]),
    ("paraphrased", "What happens if I fail a subject and want to retake it?", ["supplementary", "500"]),
    ("paraphrased", "Is there a swimming pool at the college?", ["swimming"]),
    ("out-of-dataset", "Who is the Prime Minister of India?", None),
    ("out-of-dataset", "What is the capital of France?", None),
    ("out-of-dataset", "What is the cafeteria's menu for today?", None),
    ("out-of-dataset", "Does the college offer an MBA programme?", None),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="groq")
    ap.add_argument("--model", default=None)
    ap.add_argument("--data", default="data/college_faq.csv")
    a = ap.parse_args()
    bot = RAGChatbot(a.data)
    rows, ok_count = [], 0
    for kind, q, expect in TESTS:
        res = bot.ask(q, provider=a.provider, model=a.model)
        ans = res["answer"].replace("\n", " ").replace("\u202f", " ").replace("\u00a0", " ")
        refused = NOT_FOUND.lower() in ans.lower()
        ok = refused if expect is None else (not refused and all(e.lower() in ans.lower() for e in expect))
        ok_count += ok
        top = res["sources"][0] if res["sources"] else None
        rows.append((kind, q, "REFUSE (not in dataset)" if expect is None else " + ".join(expect), ans,
                     f"{top['question']} ({top['score']:.2f})" if top else "-", "PASS" if ok else "FAIL"))
        print(("PASS" if ok else "FAIL"), q)
    with open("TEST_REPORT.md", "w", encoding="utf-8") as f:
        f.write(f"# Test Report\n\nProvider: {a.provider} | Model: {a.model or 'default'}\n\n")
        f.write(f"**Score: {ok_count}/{len(TESTS)} correctly grounded**\n\n")
        f.write("| # | Type | Question | Expected | Actual answer | Top retrieved record | Grounded correctly? |\n|---|---|---|---|---|---|---|\n")
        for i, r in enumerate(rows, 1):
            f.write(f"| {i} | " + " | ".join(c.replace("|", "/") for c in r) + " |\n")
    print(f"{ok_count}/{len(TESTS)} passed -> TEST_REPORT.md")


if __name__ == "__main__":
    main()
