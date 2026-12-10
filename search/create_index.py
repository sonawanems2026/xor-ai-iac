import os
import requests

def schema(index_name, dimensions):
    return {"name": index_name, "fields": [
      {"name":"id","type":"Edm.String","key":True,"filterable":True},
      {"name":"document_name","type":"Edm.String","searchable":True,"filterable":True},
      {"name":"source_path","type":"Edm.String","filterable":True},
      {"name":"chunk_id","type":"Edm.Int32","filterable":True},
      {"name":"content","type":"Edm.String","searchable":True},
      {"name":"content_vector","type":"Collection(Edm.Single)","searchable":True,"dimensions":dimensions,"vectorSearchProfile":"vector-profile"}],
      "vectorSearch":{"algorithms":[{"name":"hnsw","kind":"hnsw"}],"profiles":[{"name":"vector-profile","algorithm":"hnsw"}]}}

if __name__ == "__main__":
    endpoint = os.environ["SEARCH_ENDPOINT"].rstrip("/")
    index = os.environ["SEARCH_INDEX"]
    r = requests.put(f"{endpoint}/indexes/{index}?api-version=2024-07-01",
      headers={"api-key":os.environ["SEARCH_ADMIN_KEY"],"Content-Type":"application/json"},
      json=schema(index, int(os.getenv("EMBEDDING_DIMENSIONS", "1536"))), timeout=60)
    r.raise_for_status()
    print("Index ready:", index)
