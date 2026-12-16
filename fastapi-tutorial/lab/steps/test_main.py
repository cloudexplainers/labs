from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_read_item():
    response = client.get("/items/1")
    assert response.status_code == 200
    assert response.json()["name"] == "Keyboard"


def test_cost_stays_private():
    assert "cost" not in client.get("/items/1").json()


def test_bad_price_is_rejected():
    bad = {"name": "Monitor", "price": "cheap", "quantity": 5, "cost": 120}
    assert client.post("/items", json=bad).status_code == 422


def test_missing_item_is_404():
    assert client.get("/items/99").status_code == 404
    assert client.get("/items/99/supplier").status_code == 404


def test_create_item():
    new = {"name": "Monitor", "price": 189, "quantity": 5, "cost": 120}
    response = client.post("/items", json=new)
    assert response.status_code == 201
    assert "cost" not in response.json()
