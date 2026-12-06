
import pytest

from app.agent import generate_sql
from app.db import run_query
from app.guardrails import validate_sql


@pytest.mark.parametrize(
    "question, expected_columns, minimum_rows",
    [
        (
            "What is the total sales?",
            ["total_sales"],
            1
        ),
        (
            "What is the total sales by category?",
            ["category", "total_sales"],
            2
        ),
        (
            "Which region generates the highest profit?",
            ["region", "total_profit"],
            1
        ),
        (
            "Who are the top 5 customers by total sales?",
            ["customer_name", "total_sales"],
            5
        ),
        (
            "Which 10 products generate the highest profit?",
            ["product_name", "total_profit"],
            10
        ),
        (
            "What is the monthly sales trend?",
            ["month", "total_sales"],
            1
        ),
        (
            "What is the average discount by category?",
            ["category", "average_discount"],
            2
        ),
    ]
)
def test_ai_generated_queries(
    question,
    expected_columns,
    minimum_rows
):
    # Generate SQL using Ollama
    sql = generate_sql(question)

    # Check SQL safety
    valid, message = validate_sql(sql)
    assert valid, f"Unsafe SQL: {message}\nSQL: {sql}"

    # Execute SQL in DuckDB
    result = run_query(sql)

    # Check returned columns
    actual_columns = [
        column.lower() for column in result.columns
    ]

    for column in expected_columns:
        assert column in actual_columns, (
            f"Missing column: {column}\nSQL: {sql}"
        )

    # Check returned records
    assert len(result) >= minimum_rows, (
        f"Expected at least {minimum_rows} rows, "
        f"but received {len(result)}"
    )

    print(f"\nQuestion: {question}")
    print(f"Generated SQL: {sql}")
    print(f"Records returned: {len(result)}")
