
import json
import re
import ollama

from app.guardrails import validate_sql

MODEL = "qwen2.5-coder:3b"

DATABASE_SCHEMA = """
orders(
    row_id, order_id, order_date, ship_date, ship_mode,
    customer_id, customer_name, segment, country_region,
    city, state_province, postal_code, region, product_id,
    category, sub_category, product_name, sales, quantity,
    discount, profit
)
people(person, region)
returns(returned, order_id)
"""

FOLLOW_UP_PATTERN = re.compile(
    r"\b(that|those|them|these|it|its|their|same|also|"
    r"what about|how about|compare|instead|there|"
    r"previous|above|among them|which of these)\b",
    re.IGNORECASE
)


def is_follow_up(question: str) -> bool:
    return bool(FOLLOW_UP_PATTERN.search(question))


def generate_sql(question: str, chat_history: list = None) -> str:

    if not question or not question.strip():
        raise ValueError("Please enter a question.")

    system_prompt = f"""
You are a DuckDB SQL expert. Convert the user's question into
exactly one executable SELECT query.

SCHEMA:
{DATABASE_SCHEMA}

RULES:
- Use only the listed tables and columns.
- Use orders for sales, profit, customers, products, dates and regions.
- Total sales: SUM(sales).
- Total profit: SUM(profit).
- Average discount: AVG(discount).
- Total orders: COUNT(DISTINCT order_id).
- Total customers: COUNT(DISTINCT customer_id).
- Group comparisons by the relevant dimension.
- For highest/top results, ORDER BY the metric DESC.
- Use LIMIT when a specific number is requested.
- Monthly sales: strftime(CAST(order_date AS DATE), '%Y-%m').
- Group customer sales by customer_id and customer_name.
- Group product sales by product_id and product_name.
- Do not add date filters unless requested.
- Never modify data or generate INSERT, UPDATE, DELETE,
  DROP, CREATE or ALTER statements.
- Return SQL only, without Markdown or explanation.

FOLLOW-UP RULES — VERY IMPORTANT:
- Use the previous question, SQL and results to understand
  the current follow-up.
- Preserve the previous filters and selected dimension.
- If the previous question selected a region, category,
  customer or product, keep that selection when the user
  asks a follow-up about it.
- Words such as "its", "their", "it", "that" and "same"
  refer to the relevant entity from the previous result.
- If the previous result contains region = 'West' and
  the user asks "What about its total sales?", calculate
  sales for West only.
- Do not replace a previous region filter with a customer
  filter or a customer subquery.
- Do not include customers, products or other dimensions
  unless the current question explicitly requests them.
- Change only the requested metric when the user asks
  a follow-up about another metric.
- If the previous question asks for the highest or top
  entity, use that selected entity in the follow-up.

EXAMPLES:

Category sales:
SELECT category, SUM(sales) AS total_sales
FROM orders GROUP BY category
ORDER BY total_sales DESC LIMIT 1

Region profit:
SELECT region, SUM(profit) AS total_profit
FROM orders GROUP BY region
ORDER BY total_profit DESC LIMIT 1

Follow-up: Previous result was West region.
Question: What about its total sales?
SELECT region, SUM(sales) AS total_sales
FROM orders
WHERE region = 'West'
GROUP BY region

Follow-up: Previous result was Technology category.
Question: What about its profit?
SELECT category, SUM(profit) AS total_profit
FROM orders
WHERE category = 'Technology'
GROUP BY category

Monthly sales:
SELECT strftime(CAST(order_date AS DATE), '%Y-%m') AS month,
SUM(sales) AS total_sales
FROM orders GROUP BY month ORDER BY month

Top customers:
SELECT customer_id, customer_name, SUM(sales) AS total_sales
FROM orders GROUP BY customer_id, customer_name
ORDER BY total_sales DESC LIMIT 5
"""

    messages = [
        {"role": "system", "content": system_prompt}
    ]

    # Include previous conversation context for follow-ups.
    if chat_history and is_follow_up(question):

        for chat in chat_history[-2:]:

            previous_question = chat.get("question", "")
            previous_sql = chat.get("generated_sql", "")
            previous_results = chat.get("results", [])

            if previous_question:

                context = f"""
PREVIOUS CONVERSATION:
Question: {previous_question}

Generated SQL:
{previous_sql}

Previous results:
{json.dumps(previous_results[:5], default=str)}

IMPORTANT:
Use the previous results to identify the exact entity.
Preserve the previous WHERE filters.

If previous results contain:
{{
    "region": "West",
    "total_profit": 110798.82
}}

And the current question asks:
"What about its total sales?"

The correct interpretation is:
Calculate SUM(sales) WHERE region = 'West'.

Do not calculate customer sales.
Do not use a customer_id subquery.
Do not remove the region filter.
Only change the requested metric from profit to sales.
"""

                messages.append({
                    "role": "user",
                    "content": context
                })

    messages.append({
        "role": "user",
        "content": f"""
CURRENT QUESTION:
{question}

Resolve the follow-up using the previous conversation.
Preserve relevant filters and selected entities.
Return one DuckDB SELECT query only.
"""
    })

    response = ollama.chat(
        model=MODEL,
        messages=messages,
        options={
            "temperature": 0,
            "num_predict": 150,
            "num_ctx": 2048
        }
    )

    sql = response["message"]["content"].strip()

    # Remove Markdown code fences.
    sql = re.sub(
        r"^```(?:sql)?\s*|\s*```$",
        "",
        sql,
        flags=re.IGNORECASE
    ).strip()

    # Remove reasoning tags.
    sql = re.sub(
        r"<think>.*?</think>",
        "",
        sql,
        flags=re.IGNORECASE | re.DOTALL
    ).strip()

    # Extract SELECT statement.
    match = re.search(r"\bSELECT\b", sql, flags=re.IGNORECASE)

    if match:
        sql = sql[match.start():].strip()

    # Validate generated SQL.
    is_safe, message = validate_sql(sql)

    if not is_safe:
        raise ValueError(f"Generated SQL was rejected: {message}")

    return sql


def generate_insight(question: str, sql: str, results: list) -> str:

    if not results:
        return "No records were found for your question."

    first_row = results[0]

    numeric_columns = [
        key for key, value in first_row.items()
        if isinstance(value, (int, float))
        and not isinstance(value, bool)
    ]

    dimensions = [
        key for key in first_row
        if key not in numeric_columns
    ]

    record_count = len(results)

    if not numeric_columns:
        return (
            f"Analysis completed successfully. "
            f"Found {record_count} records."
        )

    # CASE 1: Only one record returned
    if record_count == 1:

        details = []

        for dimension in dimensions:
            details.append(
                f"{dimension.replace('_', ' ').title()}: "
                f"{first_row[dimension]}"
            )

        for metric in numeric_columns:
            value = float(first_row[metric] or 0)

            details.append(
                f"{metric.replace('_', ' ').title()}: "
                f"{value:,.2f}"
            )

        return (
            f"Analysis completed successfully. "
            f"Found 1 record. "
            + "; ".join(details)
        )

    # CASE 2: Multiple records returned
    insights = [
        f"Analysis completed successfully. "
        f"Found {record_count} records."
    ]

    metric_summaries = []

    for metric in numeric_columns:

        highest = max(
            results,
            key=lambda row: float(row[metric] or 0)
        )

        lowest = min(
            results,
            key=lambda row: float(row[metric] or 0)
        )

        high_value = float(highest[metric] or 0)
        low_value = float(lowest[metric] or 0)

        if dimensions:

            dimension = dimensions[0]

            metric_summaries.append(
                f"Highest {metric.replace('_', ' ')}: "
                f"{highest[dimension]} ({high_value:,.2f}); "
                f"Lowest {metric.replace('_', ' ')}: "
                f"{lowest[dimension]} ({low_value:,.2f})"
            )

        else:

            metric_summaries.append(
                f"Highest {metric.replace('_', ' ')}: "
                f"{high_value:,.2f}; "
                f"Lowest: {low_value:,.2f}"
            )

    insights.extend(metric_summaries)

    if len(numeric_columns) > 1 and dimensions:

        takeaway = []

        for metric in numeric_columns:

            highest = max(
                results,
                key=lambda row: float(row[metric] or 0)
            )

            takeaway.append(
                f"{highest[dimensions[0]]} leads in "
                f"{metric.replace('_', ' ')}"
            )

        insights.append(
            "Business takeaway: "
            + "; ".join(takeaway)
            + "."
        )

    return "\n".join(insights)
