import json
from app import app

def test_healthz():
    client = app.test_client()
    resp = client.get("/healthz")
    assert resp.status_code == 200
    payload = resp.get_json()
    assert payload["status"] == "ok"

def test_greet_default():
    client = app.test_client()
    resp = client.get("/v1/greet")
    assert resp.status_code == 200
    payload = resp.get_json()
    assert "Hello, World!" in payload["message"]

def test_greet_name():
    client = app.test_client()
    resp = client.get("/v1/greet?name=William")
    assert resp.status_code == 200
    payload = resp.get_json()
    assert "William" in payload["message"]
