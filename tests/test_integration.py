import os
import requests

def test_deployed_health():
    url=os.getenv('APP_BASE_URL')
    if not url:
        import pytest
        pytest.skip('APP_BASE_URL not set')
    response=requests.get(url.rstrip('/')+'/health',timeout=20)
    response.raise_for_status()
    assert response.json()['status']=='ok'
