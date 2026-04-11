import pytest
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "RetailIQ" in response.json()["name"]

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_stats():
    response = client.get("/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_orders" in data
    assert "total_revenue" in data
    assert data["total_orders"] > 0
    assert data["total_revenue"] > 0

def test_ask_policy():
    response = client.post("/ask", json={"question": "What is the return policy?"})
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "category" in data
    assert len(data["answer"]) > 0

def test_ask_sql():
    response = client.post("/ask", json={"question": "How many orders do we have?"})
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert len(data["answer"]) > 0

def test_ask_empty():
    response = client.post("/ask", json={"question": ""})
    assert response.status_code == 400