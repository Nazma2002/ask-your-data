# Ask Your Data – AI-Powered Business Analytics

An AI-powered business analytics application that allows users to explore business data, ask questions in natural language, generate SQL queries, and discover meaningful business insights.

## Project Overview

**Ask Your Data** is an AI-powered data analytics application built using Python, FastAPI, Streamlit, DuckDB, and Ollama.

It enables users to interact with business data using plain English instead of manually writing SQL queries. The application converts natural language questions into SQL, validates the generated queries, executes them against a DuckDB database, and presents query results and business insights through an interactive dashboard.

The application also provides business performance metrics, data visualizations, interactive filters, CSV exports, and AI response performance monitoring.

## Key Features

- **Natural Language to SQL:** Convert plain-English questions into SQL queries using a locally running LLM.
- **AI-Powered Business Insights:** Present meaningful observations from query results.
- **Interactive Dashboard:** Monitor total sales, total profit, total orders, and total customers.
- **Data Visualization:** Explore sales by category, profit by region, and monthly sales trends.
- **Conversational Data Analysis:** Ask business questions through the AI assistant and use conversational context for follow-up questions.
- **Data Filtering:** Filter records using date ranges and product categories.
- **CSV Export:** Download filtered business data.
- **SQL Validation:** Validate generated SQL before executing database queries.
- **Performance Monitoring:** Track SQL generation, database query execution, insight generation, and total response time.
- **Local AI Processing:** Run the language model locally using Ollama.

## Dashboard Screenshots

### 1. Business Overview

Displays key business performance indicators, including total sales, profit, orders, and customers.

![Business Overview](screenshots/business-overview.png)

### 2. Category and Regional Performance

Visualizes sales across product categories and profit across business regions.

![Category and Regional Performance](screenshots/category-regional-performance.png)

### 3. Monthly Sales Trend

Displays monthly sales performance over time to help identify trends and changes.

![Monthly Sales Trend](screenshots/monthly-sales-trend.png)

### 4. AI Data Assistant

Allows users to ask questions in natural language and receive generated SQL and query results.

![AI Data Assistant](screenshots/ai-data-assistant.png)

### 5. Business Insights and Query Results

Displays the analysis summary and the results returned by the database.

![Business Insights](screenshots/business-insights.png)

### 6. SQL Generation and Performance Monitoring

Shows the generated SQL query and performance details, including SQL generation time, database query time, insight generation time, and total response time.

![SQL Performance](screenshots/sql-performance.png)

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive dashboard and user interface |
| FastAPI | Backend API development |
| DuckDB | Analytical database |
| Ollama | Local LLM execution |
| Qwen2.5-Coder 7B | Natural language to SQL generation |
| Pandas | Data processing |
| Altair | Data visualization |
| Pytest | Automated testing |
| SQL | Data querying and analysis |

## Project Architecture

User Question → Streamlit UI → FastAPI Backend → Ollama LLM → SQL Validation → DuckDB → Query Results and Business Insights → Streamlit UI

## Project Structure

```text
ask-your-data/
│
├── app/
│   ├── main.py
│   ├── agent.py
│   ├── db.py
│   └── guardrails.py
│
├── data/
│   └── superstore.duckdb
│
├── eval/
├── screenshots/
│   ├── ai-data-assistant.png
│   ├── business-insights.png
│   ├── business-overview.png
│   ├── category-regional-performance.png
│   ├── monthly-sales-trend.png
│   └── sql-performance.png
│
├── tests/
├── ui.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Nazma2002/ask-your-data.git
cd ask-your-data
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ollama

Download and install Ollama:

https://ollama.com/

Pull the required language model:

```bash
ollama pull qwen2.5-coder:7b
```

Ensure Ollama is running before starting the application.

### 5. Prepare the Database

Make sure the Superstore DuckDB database is available at:

```text
data/superstore.duckdb
```

### 6. Start the FastAPI Backend

```bash
python -m uvicorn app.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

### 7. Start the Streamlit Dashboard

Open another terminal, activate the virtual environment, and run:

```bash
python -m streamlit run ui.py
```

Dashboard URL:

http://localhost:8501

## Example Business Questions

Users can ask questions such as:

- Which product category has the highest total sales?
- Which region generates the highest profit?
- Compare total sales and total profit for West and East.
- Show monthly sales for the West region.
- What about its average profit?
- What are the top five products by total sales?

## Automated Testing

Run the automated test suite using:

```bash
python -m pytest -v
```

The project includes tests for SQL validation and application functionality.

## Future Enhancements

- Advanced conversational analytics.
- More business performance metrics.
- Improved SQL validation and query optimization.
- Additional database and data source integrations.
- Enhanced business insight generation.
- Cloud deployment.

## Author

**Nazma Shaik**

Data Analytics | Python | SQL | Power BI | Generative AI

GitHub: https://github.com/Nazma2002

Project Repository: https://github.com/Nazma2002/ask-your-data