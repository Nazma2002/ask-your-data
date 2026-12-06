
import pandas as pd
from fastapi.testclient import TestClient

import app.main as api


client = TestClient(api.app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_summary_endpoint():
    response = client.get("/summary")

    assert response.status_code == 200

    data = response.json()

    assert "total_sales" in data
    assert "total_profit" in data
    assert "total_orders" in data
    assert "total_customers" in data


def test_ask_endpoint_success(monkeypatch):
    monkeypatch.setattr(
        api,
        "generate_sql",
        lambda question, chat_history=None:
            "SELECT category, SUM(sales) AS total_sales "
            "FROM orders GROUP BY category "
            "ORDER BY total_sales DESC LIMIT 1"
    )

    monkeypatch.setattr(
        api,
        "run_query",
        lambda sql: pd.DataFrame([
            {"category": "Technology", "total_sales": 839893.28}
        ])
    )

    monkeypatch.setattr(
        api,
        "generate_insight",
        lambda question, sql, results:
            "Technology has the highest total sales."
    )

    response = client.post(
        "/ask",
        json={
            "question": "Which category has the highest sales?",
            "chat_history": []
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["results"][0]["category"] == "Technology"
    assert "performance" in data


def test_ask_endpoint_blocks_unsafe_sql(monkeypatch):
    monkeypatch.setattr(
        api,
        "generate_sql",
        lambda question, chat_history=None: "DELETE FROM orders"
    )

    response = client.post(
        "/ask",
        json={
            "question": "Delete all records",
            "chat_history": []
        }
    )

    assert response.status_code == 400
