from fastapi.testclient import TestClient
from app.main import app
from search.create_index import schema

def test_health():
    assert TestClient(app).get('/health').json() == {'status':'ok'}

def test_empty_search(monkeypatch):
    monkeypatch.setattr('app.main.retrieve', lambda question: [])
    result=TestClient(app).post('/ask',json={'question':'What is the minimum password length?'})
    assert result.status_code == 200
    assert 'does not contain' in result.json()['answer']

def test_index_schema():
    s=schema('idx-test',1536)
    assert s['fields'][-1]['dimensions'] == 1536

def test_question_validation():
    assert TestClient(app).post('/ask',json={'question':'x'}).status_code == 422
