import time
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.agent import generate_sql, generate_insight
from app.db import run_query
from app.guardrails import validate_sql

app = FastAPI(
    title="Ask Your Data API",
    description="AI-powered data analyst using Ollama and DuckDB",
    version="1.0.0"
)


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    chat_history: list = Field(default_factory=list)

@app.get("/")
def home():
    return {
        "message": "Ask Your Data API is running!",
        "status": "success"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}



@app.get("/summary")
def dashboard_summary():
    try:
        result = run_query("""
            SELECT
                ROUND(SUM(sales), 2) AS total_sales,
                ROUND(SUM(profit), 2) AS total_profit,
                COUNT(DISTINCT order_id) AS total_orders,
                COUNT(DISTINCT customer_id) AS total_customers
            FROM orders
        """)

        return result.to_dict(orient="records")[0]

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to calculate dashboard summary: {error}"
        )

@app.get("/sales-by-category")
def sales_by_category():
    try:
        result = run_query("""
            SELECT
                category,
                ROUND(SUM(sales), 2) AS total_sales
            FROM orders
            GROUP BY category
            ORDER BY total_sales DESC
        """)

        return result.to_dict(orient="records")

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to fetch category sales: {error}"
        )

@app.get("/profit-by-region")
def profit_by_region():
    try:
        result = run_query("""
            SELECT
                region,
                ROUND(SUM(profit), 2) AS total_profit
            FROM orders
            GROUP BY region
            ORDER BY total_profit DESC
        """)

        return result.to_dict(orient="records")

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to fetch regional profit: {error}"
        )

@app.get("/monthly-sales")
def monthly_sales():
    try:
        result = run_query("""
            SELECT
                strftime(CAST(order_date AS DATE), '%Y-%m') AS month,
                ROUND(SUM(sales), 2) AS total_sales
            FROM orders
            GROUP BY month
            ORDER BY month
        """)

        return result.to_dict(orient="records")

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to fetch monthly sales: {error}"
        )

@app.get("/filter-options")
def filter_options():
    try:
        dates = run_query("""
            SELECT
                MIN(CAST(order_date AS DATE)) AS min_date,
                MAX(CAST(order_date AS DATE)) AS max_date
            FROM orders
        """)

        categories = run_query("""
            SELECT DISTINCT category
            FROM orders
            ORDER BY category
        """)

        return {
            "min_date": str(dates.iloc[0]["min_date"]),
            "max_date": str(dates.iloc[0]["max_date"]),
            "categories": categories["category"].tolist()
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to fetch filter options: {error}"
        )

from datetime import date

@app.get("/filtered-dashboard")
def filtered_dashboard(
    start_date: date,
    end_date: date,
    category: str = "All"
):
    try:
        if start_date > end_date:
            raise HTTPException(
                status_code=400,
                detail="Start date cannot be after end date."
            )

        allowed_categories = [
            "Furniture",
            "Office Supplies",
            "Technology",
            "All"
        ]

        if category not in allowed_categories:
            raise HTTPException(
                status_code=400,
                detail="Invalid category."
            )

        where_clause = f"""
            CAST(order_date AS DATE)
            BETWEEN DATE '{start_date}' AND DATE '{end_date}'
        """

        if category != "All":
            where_clause += f" AND category = '{category}'"

        summary = run_query(f"""
            SELECT
                ROUND(SUM(sales), 2) AS total_sales,
                ROUND(SUM(profit), 2) AS total_profit,
                COUNT(DISTINCT order_id) AS total_orders,
                COUNT(DISTINCT customer_id) AS total_customers
            FROM orders
            WHERE {where_clause}
        """)

        category_sales = run_query(f"""
            SELECT category, ROUND(SUM(sales), 2) AS total_sales
            FROM orders
            WHERE {where_clause}
            GROUP BY category
            ORDER BY total_sales DESC
        """)

        regional_profit = run_query(f"""
            SELECT region, ROUND(SUM(profit), 2) AS total_profit
            FROM orders
            WHERE {where_clause}
            GROUP BY region
            ORDER BY total_profit DESC
        """)

        monthly_sales = run_query(f"""
            SELECT
                strftime(CAST(order_date AS DATE), '%Y-%m') AS month,
                ROUND(SUM(sales), 2) AS total_sales
            FROM orders
            WHERE {where_clause}
            GROUP BY month
            ORDER BY month
        """)

        return {
            "summary": summary.to_dict(orient="records")[0],
            "category_sales": category_sales.to_dict(orient="records"),
            "regional_profit": regional_profit.to_dict(orient="records"),
            "monthly_sales": monthly_sales.to_dict(orient="records")
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to filter dashboard: {error}"
        )

@app.get("/export-data")
def export_data(
    start_date: date,
    end_date: date,
    category: str = "All"
):
    try:
        if start_date > end_date:
            raise HTTPException(
                status_code=400,
                detail="Start date cannot be after end date."
            )

        allowed_categories = [
            "All",
            "Furniture",
            "Office Supplies",
            "Technology"
        ]

        if category not in allowed_categories:
            raise HTTPException(
                status_code=400,
                detail="Invalid category."
            )

        where_clause = f"""
            CAST(order_date AS DATE)
            BETWEEN DATE '{start_date}' AND DATE '{end_date}'
        """

        if category != "All":
            where_clause += f" AND category = '{category}'"

        result = run_query(f"""
            SELECT
                order_id,
                order_date,
                ship_date,
                customer_name,
                segment,
                region,
                category,
               "sub-category" AS sub_category,
                product_name,
                sales,
                quantity,
                discount,
                profit
            FROM orders
            WHERE {where_clause}
            ORDER BY order_date
        """)

        import json

        records = json.loads(
            result.to_json(
                orient="records",
                date_format="iso"
            )
        )

        return {
            "total_records": len(records),
            "data": records
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to export data: {error}"
        )


@app.post("/ask")
def ask_question(request: QuestionRequest):
    try:
        total_start = time.perf_counter()

        # Step 1: Generate SQL
        sql_start = time.perf_counter()

        sql = generate_sql(
            request.question,
            request.chat_history
        )

        sql_time = time.perf_counter() - sql_start

        # Step 2: Validate SQL
        is_safe, message = validate_sql(sql)

        if not is_safe:
            raise HTTPException(
                status_code=400,
                detail=message
            )

        # Step 3: Execute SQL
        query_start = time.perf_counter()

        result = run_query(sql)

        query_time = time.perf_counter() - query_start

        # Step 4: Convert results into JSON records
        records = json.loads(
            result.to_json(
                orient="records",
                date_format="iso"
            )
        )

        # Step 5: Generate business insight
        insight_start = time.perf_counter()

        insight = generate_insight(
            request.question,
            sql,
            records
        )

        insight_time = time.perf_counter() - insight_start

        total_time = time.perf_counter() - total_start

        # Step 6: Print performance details
        print("\n========== PERFORMANCE ==========")
        print(f"SQL generation: {sql_time:.2f} seconds")
        print(f"Database query: {query_time:.2f} seconds")
        print(f"Insight generation: {insight_time:.2f} seconds")
        print(f"Total time: {total_time:.2f} seconds")
        print("=================================\n")

        return {
            "question": request.question,
            "generated_sql": sql,
            "results": records,
            "insight": insight,
            "status": "success",
            "performance": {
                "sql_generation_seconds": round(sql_time, 2),
                "database_query_seconds": round(query_time, 2),
                "insight_generation_seconds": round(insight_time, 2),
                "total_seconds": round(total_time, 2)
            }
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to process question: {error}"
        )
