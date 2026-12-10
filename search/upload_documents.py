"""Reusable Azure AI Search indexing helper, imported by Fabric notebook."""
import requests

def upload(endpoint, index, admin_key, documents):
    url=f"{endpoint.rstrip('/')}/indexes/{index}/docs/index?api-version=2024-07-01"
    response=requests.post(url, headers={"api-key":admin_key,"Content-Type":"application/json"},
                           json={"value":[{"@search.action":"mergeOrUpload", **doc} for doc in documents]}, timeout=120)
    response.raise_for_status()
    failed=[x for x in response.json().get("value", []) if not x.get("status")]
    if failed:
        raise RuntimeError(f"Indexing failed for {len(failed)} chunks")
    return len(documents)
