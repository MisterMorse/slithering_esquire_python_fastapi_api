from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)

def test_root_code():
    response = client.get("/")
    assert response.status_code == 200

def test_root_content():
    response = client.get("/")
    assert response.content == b'{"status":"Healthy"}'
    