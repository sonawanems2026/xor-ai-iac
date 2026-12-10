"""Basic POC evaluation; this is NOT a semantic correctness or safety evaluator."""
import json, os, requests
base=os.environ['APP_BASE_URL'].rstrip('/')
items=json.load(open('tests/evaluation_dataset.json',encoding='utf-8'))
for item in items:
    r=requests.post(base+'/ask',json={'question':item['question']},timeout=120)
    r.raise_for_status()
    data=r.json()
    if not data.get('answer'):
        raise AssertionError('Empty answer')
    if item['must_cite_source'] and not data.get('sources'):
        raise AssertionError('No retrieved sources; check ingestion')
    print('PASS',item['question'])
