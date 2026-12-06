
from app.guardrails import validate_sql


def test_select_query_allowed():
    valid, message = validate_sql(
        "SELECT * FROM orders"
    )
    assert valid is True


def test_delete_query_blocked():
    valid, message = validate_sql(
        "DELETE FROM orders"
    )
    assert valid is False


def test_drop_query_blocked():
    valid, message = validate_sql(
        "DROP TABLE orders"
    )
    assert valid is False


def test_multiple_queries_blocked():
    valid, message = validate_sql(
        "SELECT * FROM orders; DROP TABLE orders"
    )
    assert valid is False


def test_empty_query_blocked():
    valid, message = validate_sql("")
    assert valid is False
