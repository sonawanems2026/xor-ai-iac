import os
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="ITT Password Policy Assistant")

class Question(BaseModel):
    question: str = Field(min_length=3, max_length=1000)

def retrieve(question: str):
    endpoint = os.environ["SEARCH_ENDPOINT"].rstrip("/")
    index = os.environ["SEARCH_INDEX"]
    key = os.environ["SEARCH_QUERY_KEY"]
    url = f"{endpoint}/indexes/{index}/docs/search?api-version=2024-07-01"
    r = requests.post(url, headers={"api-key": key, "Content-Type": "application/json"},
                      json={"search": question, "top": 5, "select": "id,content,document_name,source_path,chunk_id"}, timeout=30)
    r.raise_for_status()
    return r.json().get("value", [])

def answer_with_context(question: str, chunks: list):
    endpoint = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
    deployment = os.environ["CHAT_DEPLOYMENT"]
    version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21")
    context = "\n\n".join(f"[{c.get('document_name')} chunk {c.get('chunk_id')}] {c.get('content', '')}" for c in chunks)
    instructions = open("/app/app/instructions.md", encoding="utf-8").read() if os.path.exists("/app/app/instructions.md") else "Answer only from context."
    r = requests.post(f"{endpoint}/openai/deployments/{deployment}/chat/completions?api-version={version}",
       headers={"api-key": os.environ["AZURE_OPENAI_API_KEY"], "Content-Type": "application/json"},
       json={"messages": [{"role":"system","content":instructions},
                          {"role":"user","content":f"Context:\n{context}\n\nQuestion: {question}"}], "temperature":0}, timeout=90)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/ask")
def ask(body: Question):
    try:
        chunks = retrieve(body.question)
        if not chunks:
            return {"answer":"The provided password policy does not contain this information.", "sources":[]}
        return {"answer":answer_with_context(body.question, chunks),
                "sources":[{"document_name":c.get("document_name"), "chunk_id":c.get("chunk_id"), "source_path":c.get("source_path")} for c in chunks]}
    except (requests.RequestException, KeyError) as exc:
        raise HTTPException(status_code=502, detail="Upstream service unavailable") from exc
