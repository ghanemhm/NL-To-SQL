"""
Integration tests for the FastAPI routes.
These tests mock the LLM and database to avoid external dependencies.
"""

from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def mock_db_and_llm():
    """Mock all external calls so tests run without Postgres or Anthropic."""
    with (
        patch("app.api.routes.get_schema_info") as mock_schema,
        patch("app.api.routes.generate_sql") as mock_gen,
        patch("app.api.routes.execute_user_query") as mock_exec,
        patch("app.api.routes.get_db") as mock_get_db,
    ):
        mock_schema.return_value = {
            "sales": [
                {"name": "product", "type": "varchar", "nullable": False},
                {"name": "amount", "type": "numeric", "nullable": False},
            ]
        }
        mock_gen.return_value = {
            "sql": "SELECT product, SUM(amount) AS revenue FROM sales GROUP BY product",
            "explanation": "Groups sales by product and sums revenue.",
            "raw_prompt": "prompt text",
            "raw_response": '{"sql": "SELECT ...", "explanation": "..."}',
        }
        mock_exec.return_value = (
            ["product", "revenue"],
            [["Laptop Pro", 50000], ["Monitor", 20000]],
            12.3,
        )

        # Mock DB session
        mock_record = MagicMock()
        mock_record.id = 1
        mock_record.created_at = datetime.utcnow()
        db = MagicMock()
        db.add = MagicMock()
        db.commit = MagicMock()
        db.refresh = MagicMock(side_effect=lambda r: setattr(r, "id", 1) or setattr(r, "created_at", datetime.utcnow()))
        mock_get_db.return_value = iter([db])

        yield


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_query_endpoint_success():
    resp = client.post(
        "/api/query",
        json={"question": "What are the top products by revenue?", "dataset": "sales"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "sql" in data
    assert "explanation" in data
    assert "columns" in data
    assert data["row_count"] == 2


def test_query_empty_question():
    resp = client.post("/api/query", json={"question": "   ", "dataset": "sales"})
    assert resp.status_code == 400


def test_schema_endpoint():
    with patch("app.api.routes.get_schema_info") as mock_schema:
        mock_schema.return_value = {
            "sales": [{"name": "product", "type": "varchar", "nullable": False}]
        }
        resp = client.get("/api/schema")
        assert resp.status_code == 200
        data = resp.json()
        assert "tables" in data
        assert "sales" in data["tables"]
