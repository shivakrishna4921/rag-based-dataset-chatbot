# RAG-Based College FAQ Chatbot

A Retrieval-Augmented Generation (RAG) chatbot that answers **only** from a supplied dataset
(`data/college_faq.csv`, a 47-record College FAQ). If the answer is not in the dataset, it replies:
*"I could not find this information in the provided dataset."*

> **Note on the dataset:** the FAQ is sample data created for this assignment (fictional college), not real institutional data. You can upload your own CSV/JSON from the app sidebar.

## Architecture
```
User Question -> Sentence-Transformer embedding -> FAISS vector index -> Top-k records
              -> LLM prompt with ONLY that context (Groq / Ollama) -> Grounded answer with citations -> Streamlit UI
```

## Project structure
| File | Purpose |
|---|---|
| `data/college_faq.csv` | Source dataset (question, answer, category) |
| `rag/data.py` | Load CSV/JSON, clean missing and duplicate records, build text chunks |
| `rag/retriever.py` | Embeddings (`all-MiniLM-L6-v2`) + FAISS cosine index + top-k search |
| `rag/llm.py` | Grounded prompt + LLM call (Groq `openai/gpt-oss-120b` by default, or Ollama) |
| `rag/pipeline.py` | Full pipeline with similarity-threshold guard |
| `app.py` | Streamlit chat UI |
| `pages/1_Evaluation.py` | Streamlit evaluation page (retrieval hit rate and answer accuracy) |
| `evaluate.py` | Command-line test runner that writes `TEST_REPORT.md` |
| `TEST_REPORT.md` | Results of 14 test questions |
| `screenshots/` | Screenshots of the working chatbot |

## Anti-hallucination design
1. The system prompt says: *answer using only the retrieved context; if the context does not contain the answer, say "I could not find this information in the provided dataset."*
2. `temperature=0`.
3. Similarity threshold (`MIN_SCORE=0.30` in `rag/pipeline.py`): if the best match is too weak, the bot refuses without calling the LLM.
4. Answers end with the numbers of the context records used, e.g. `(Source: [1])`.

## Setup
```bash
python -m venv venv
venv\Scripts\activate            # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```
Get a free API key at https://console.groq.com/keys, then set it:
```bash
set GROQ_API_KEY=your_key_here          # Windows Command Prompt
$env:GROQ_API_KEY="your_key_here"       # Windows PowerShell
export GROQ_API_KEY=your_key_here       # Mac/Linux
```
Alternatively, paste the key into the sidebar box when the app starts.

Using Ollama instead: install Ollama, run `ollama pull llama3.2`, and choose "ollama" in the sidebar.

> Groq retires models from time to time. If you get a "model not found" error, type another model name from https://console.groq.com/docs/models in the sidebar's Model box.

## Run
```bash
streamlit run app.py          # chat UI (the Evaluation page is in the sidebar navigation)
python evaluate.py            # runs 14 test questions and writes TEST_REPORT.md
```

## Testing
`evaluate.py` and the Evaluation page run 14 questions: 5 factual, 5 paraphrased and 4 out-of-dataset.
Latest result: **14/14 correctly grounded** (see `TEST_REPORT.md`). Out-of-dataset questions are refused,
either by the similarity threshold or by the LLM following the grounding prompt.

## Bonus features included
- Retrieved source rows with similarity scores
- Inline source citations in answers
- Conversation history shown in the chat (each question is answered independently)
- Upload-your-own-dataset (CSV/JSON with `question` and `answer` columns)
- Multiple LLM options (Groq models, Ollama)
- Evaluation page comparing retrieval hit rate and answer accuracy

## Screenshots
See the `screenshots/` folder: factual question, paraphrased question, and out-of-dataset refusal.

## Limitations
- Small, fictional sample dataset.
- The 0.30 similarity threshold may need tuning for other datasets.
- The chatbot does not use earlier messages as memory, so each question must be self-contained.
- Ollama support is included but was not tested; Groq was used for all tests.