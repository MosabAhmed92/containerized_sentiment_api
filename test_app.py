import pytest
from fastapi.testclient import TestClient
from app import app

@pytest.fixture(scope="session")
def client():
    with TestClient(app = app) as c:
        yield c

# ARRANGE
def test_classify_valid_response(client):
    # ARRANGE
    # ACT
    response = client.post("/classify", json = {"text":"this is a testing text"})
    # ASSERT
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body["label"], str)  
    assert (body['label'] in {"Positive", "Negative", "Neutral"})
    assert isinstance(body["score"], float) 
    assert (0 <= body['score'] <= 1)

def test_classify_invalid_input(client):

    response = client.post("/classify", json = {"text" : 123})
    assert response.status_code == 422

def test_health_live(client):
    response = client.get("/health/live")
    assert response.status_code == 200

def test_health_ready(client):
    response = client.get("/health/ready")
    assert response.status_code == 200