"""Glue: question -> retrieve top-k -> (threshold guard) -> LLM -> grounded answer."""
from .data import load_dataset, build_documents
from .retriever import Retriever
from .llm import generate, NOT_FOUND

# If even the best match is below this cosine score the question is out of scope,
# so we refuse without calling the LLM (extra protection against hallucination).
MIN_SCORE = 0.30


class RAGChatbot:
    def __init__(self, dataset_path):
        self.df = load_dataset(dataset_path)
        self.docs = build_documents(self.df)
        self.retriever = Retriever(self.docs)

    def ask(self, question, k=4, provider="groq", model=None):
        hits = self.retriever.search(question, k=k)
        if not hits or hits[0]["score"] < MIN_SCORE:
            return {"answer": NOT_FOUND, "sources": hits, "grounded": False}
        answer = generate(question, hits, provider, model)
        return {"answer": answer, "sources": hits, "grounded": NOT_FOUND not in answer}
