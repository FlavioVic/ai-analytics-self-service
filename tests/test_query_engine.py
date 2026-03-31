"""
Tests for the NL query endpoint and SQL validator.

Integration tests mock GeminiAdapter.convert so no real AI call is made,
but the database session and SQL execution are exercised for real.
"""
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.security.sql_validator import is_sql_query_safe

client = TestClient(app)

_MOCK_PATH = "app.infrastructure.ai.gemini_adapter.GeminiAdapter.convert"


# ---------------------------------------------------------------------------
# SQL Validator unit tests
# ---------------------------------------------------------------------------


class TestSqlValidator:
    def test_allows_simple_select(self):
        assert is_sql_query_safe("SELECT * FROM products") is True

    def test_allows_select_lowercase(self):
        assert is_sql_query_safe("select name from customers where age > 40") is True

    def test_blocks_drop(self):
        assert is_sql_query_safe("DROP TABLE users") is False

    def test_blocks_update(self):
        assert is_sql_query_safe("UPDATE customers SET name = 'test'") is False

    def test_blocks_insert(self):
        assert is_sql_query_safe("INSERT INTO products VALUES (1, 'x')") is False

    def test_blocks_delete(self):
        assert is_sql_query_safe("DELETE FROM customers") is False

    def test_blocks_non_sql_string(self):
        assert is_sql_query_safe("this is not a sql query") is False

    def test_blocks_multi_statement(self):
        assert is_sql_query_safe("SELECT * FROM t; DROP TABLE t") is False

    def test_strips_single_line_comment_before_checking(self):
        assert is_sql_query_safe("SELECT * FROM t -- DROP TABLE t") is True

    def test_strips_multiline_comment_before_checking(self):
        assert is_sql_query_safe("SELECT * FROM t /* DROP TABLE t */") is True

    def test_blocks_drop_hidden_after_comment(self):
        assert is_sql_query_safe("/* comment */ DROP TABLE t") is False


# ---------------------------------------------------------------------------
# QueryRequest schema validation unit tests
# ---------------------------------------------------------------------------


class TestQueryRequestSchema:
    def test_empty_string_rejected(self):
        response = client.post("/api/v1/query/", json={"natural_language_query": ""})
        assert response.status_code == 422

    def test_whitespace_only_rejected(self):
        response = client.post("/api/v1/query/", json={"natural_language_query": "   "})
        assert response.status_code == 422

    def test_too_long_rejected(self):
        response = client.post(
            "/api/v1/query/", json={"natural_language_query": "x" * 3000}
        )
        assert response.status_code == 422


# ---------------------------------------------------------------------------
# NL Query endpoint integration tests
# ---------------------------------------------------------------------------


class TestNaturalLanguageQueryEndpoint:
    @patch(_MOCK_PATH)
    def test_successful_query(self, mock_convert):
        mock_convert.return_value = ("Lista de clientes.", "SELECT * FROM customers")

        response = client.post(
            "/api/v1/query/", json={"natural_language_query": "listar clientes"}
        )

        assert response.status_code == 200
        body = response.json()
        assert body["natural_language_query"] == "listar clientes"
        assert body["sql_query"] == "SELECT * FROM customers"
        assert "Lista de clientes" in body["interpretation"]
        assert isinstance(body["results"], dict)

    @patch(_MOCK_PATH)
    def test_unsafe_sql_is_rejected(self, mock_convert):
        mock_convert.return_value = ("Apagar clientes.", "DROP TABLE customers")

        response = client.post(
            "/api/v1/query/", json={"natural_language_query": "apagar todos os clientes"}
        )

        assert response.status_code == 400
        assert "SELECT" in response.json()["detail"]
