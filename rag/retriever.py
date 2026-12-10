"""Step 3-5: embeddings (Sentence Transformers) + FAISS vector index + top-k retrieval."""
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


class Retriever:
    def __init__(self, docs, model_name="sentence-transformers/all-MiniLM-L6-v2"):
        self.docs = docs
        self.model = SentenceTransformer(model_name)
        emb = self.model.encode([d["text"] for d in docs], normalize_embeddings=True,
                                convert_to_numpy=True).astype("float32")
        # inner product on normalised vectors == cosine similarity
        self.index = faiss.IndexFlatIP(emb.shape[1])
        self.index.add(emb)

    def search(self, query, k=4, min_score=0.0):
        q = self.model.encode([query], normalize_embeddings=True, convert_to_numpy=True).astype("float32")
        scores, ids = self.index.search(q, min(k, len(self.docs)))
        return [{**self.docs[i], "score": float(s)} for s, i in zip(scores[0], ids[0])
                if i != -1 and s >= min_score]
