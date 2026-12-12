"""Step 6-7: grounded answer generation. Supports Groq (default) and Ollama."""
import os
import requests

NOT_FOUND = "I could not find this information in the provided dataset."

SYSTEM_PROMPT = (
    "You are a college FAQ assistant. Answer using only the retrieved context. "
    f"If the context does not contain the answer, say exactly: \"{NOT_FOUND}\" "
    "Do not use outside knowledge and do not invent facts. Keep the answer short and clear. "
    "When you answer, end with the numbers of the context records you used, like (Source: [1])."
)


def build_prompt(question, contexts):
    ctx = "\n\n".join(f"[{i+1}] {c['text']}" for i, c in enumerate(contexts))
    return f"Context:\n{ctx}\n\nQuestion: {question}\n\nAnswer using only the context above."


def generate(question, contexts, provider="groq", model=None):
    prompt = build_prompt(question, contexts)
    if provider == "ollama":
        model = model or "llama3.2"
        r = requests.post(os.getenv("OLLAMA_URL", "http://localhost:11434") + "/api/chat",
                          json={"model": model, "stream": False, "options": {"temperature": 0},
                                "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                                             {"role": "user", "content": prompt}]}, timeout=120)
        r.raise_for_status()
        return r.json()["message"]["content"].strip()
    from groq import Groq
    client = Groq(api_key=os.environ["GROQ_API_KEY"])
    resp = client.chat.completions.create(
        model=model or "openai/gpt-oss-120b", temperature=0,
        messages=[{"role": "system", "content": SYSTEM_PROMPT},
                  {"role": "user", "content": prompt}])
    return resp.choices[0].message.content.strip()
