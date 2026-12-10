# Fabric Notebook (Python). Attach a Lakehouse and install pypdf if needed: %pip install pypdf requests
# Provide environment values through a secure notebook configuration / Key Vault, never hardcode keys.
import os, io, hashlib, requests
from pypdf import PdfReader

PDF_PATH = "/lakehouse/default/Files/policies/password_policy.pdf"
SEARCH_ENDPOINT = os.environ["SEARCH_ENDPOINT"].rstrip("/")
SEARCH_INDEX = os.environ["SEARCH_INDEX"]
SEARCH_ADMIN_KEY = os.environ["SEARCH_ADMIN_KEY"]
AZURE_OPENAI_ENDPOINT = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
AZURE_OPENAI_API_KEY = os.environ["AZURE_OPENAI_API_KEY"]
EMBEDDING_DEPLOYMENT = os.environ["EMBEDDING_DEPLOYMENT"]
API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21")

reader = PdfReader(PDF_PATH)
text = "\n".join((page.extract_text() or "") for page in reader.pages)
if not text.strip():
    raise ValueError("PDF has no extractable text; use OCR for scanned documents")

# Character chunking for POC; production should use tokenizer-aware chunking and preserve page citations.
size, overlap = 1200, 200
chunks = [text[i:i+size] for i in range(0, len(text), size-overlap)]
name = os.path.basename(PDF_PATH)
source = "Files/policies/" + name

def embedding(content):
    r = requests.post(f"{AZURE_OPENAI_ENDPOINT}/openai/deployments/{EMBEDDING_DEPLOYMENT}/embeddings?api-version={API_VERSION}",
      headers={"api-key":AZURE_OPENAI_API_KEY,"Content-Type":"application/json"},
      json={"input":content},timeout=60)
    r.raise_for_status()
    return r.json()["data"][0]["embedding"]

docs=[]
for i, chunk in enumerate(chunks):
    docs.append({"@search.action":"mergeOrUpload",
      "id":hashlib.sha256(f"{source}:{i}".encode()).hexdigest(),
      "document_name":name,"source_path":source,"chunk_id":i,
      "content":chunk,"content_vector":embedding(chunk)})

# Batch upload to avoid request size limits.
for start in range(0,len(docs),100):
    r=requests.post(f"{SEARCH_ENDPOINT}/indexes/{SEARCH_INDEX}/docs/index?api-version=2024-07-01",
      headers={"api-key":SEARCH_ADMIN_KEY,"Content-Type":"application/json"},
      json={"value":docs[start:start+100]},timeout=120)
    r.raise_for_status()
    failures=[v for v in r.json().get("value",[]) if not v.get("status")]
    if failures:
        raise RuntimeError(f"Failed to index {len(failures)} chunks")
print(f"Indexed {len(docs)} chunks from {name}")
