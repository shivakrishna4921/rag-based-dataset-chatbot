# RAG-Based College FAQ Chatbot

A Retrieval-Augmented Generation chatbot that answers **only** from a supplied dataset
(`data/college_faq.csv`, a 47-record College FAQ). If the answer is not in the dataset it replies:
*"I could not find this information in the provided dataset."*

## Architecture
```
User Question -> Sentence-Transformer embedding -> FAISS vector index -> Top-k records
              -> LLM prompt with ONLY that context (Groq / Ollama) -> Grounded answer -> Streamlit UI
```

| Step | File |
|---|---|
| Load + clean dataset (nulls, duplicates), build chunks | `rag/data.py` |
| Embeddings (`all-MiniLM-L6-v2`) + FAISS cosine index + top-k | `rag/retriever.py` |
| Grounded prompt + LLM call (Groq `llama-3.1-8b-instant` or Ollama) | `rag/llm.py` |
| Pipeline with similarity-threshold guard | `rag/pipeline.py` |
| Streamlit chat UI (sources, scores, history, upload dataset, 2 LLM providers) | `app.py` |
| Evaluation / test report generator | `evaluate.py` |

## Anti-hallucination design
1. System prompt: *answer using only the retrieved context; otherwise say "I could not find this information in the provided dataset."*
2. `temperature=0`.
3. Similarity threshold (`MIN_SCORE=0.30` in `rag/pipeline.py`): if the best match is too weak the bot refuses without calling the LLM.

## Setup
```bash
python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
export GROQ_API_KEY=your_key_here                    # free key: https://console.groq.com   (Windows: set GROQ_API_KEY=...)
```
Using Ollama instead: install Ollama, run `ollama pull llama3.2`, and pick "ollama" in the sidebar.

## Run
```bash
streamlit run app.py          # chat UI
python evaluate.py            # runs 14 test questions and writes TEST_REPORT.md
```

## Bonus features included
Retrieved sources with similarity scores, conversation history, upload-your-own-dataset (CSV/JSON with `question`,`answer` columns), multiple LLM providers (Groq/Ollama).

## Screenshots
See the `screenshots/` folder.

## Limitations
Small dataset; the 0.30 threshold may need tuning for other datasets; the dataset is fictional sample data.
