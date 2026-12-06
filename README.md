\# Ask Your Data – AI-Powered Business Analytics



An AI-powered analytics application that allows users to ask questions about business data in natural language and receive SQL queries, query results, and automated business insights.



\## Project Overview



Ask Your Data combines a local Large Language Model (LLM), FastAPI, DuckDB, and Streamlit to make business data analysis easier.



Users can ask questions in plain English instead of writing SQL manually. The application generates SQL, validates it, executes it against the database, and presents the results with business insights.



\## Key Features



\- \*\*Natural Language to SQL:\*\* Convert plain-English questions into SQL queries.

\- \*\*AI-Powered Insights:\*\* Automatically identify highest and lowest values and summarize business performance.

\- \*\*Interactive Dashboard:\*\* View sales, profit, orders, and customer KPIs.

\- \*\*Data Visualization:\*\* Explore category sales, regional profit, and monthly sales trends.

\- \*\*Follow-up Questions:\*\* Ask contextual questions using previous conversation history.

\- \*\*Data Filtering:\*\* Filter business data by date and category.

\- \*\*CSV Export:\*\* Download filtered results.

\- \*\*SQL Validation:\*\* Validate generated SQL before execution.

\- \*\*Performance Monitoring:\*\* Track SQL generation, database query, insight generation, and total response time.

\- \*\*Local AI Processing:\*\* Use Ollama to run the language model locally.



\## Technology Stack



| Technology | Purpose |

|---|---|

| Python | Application development |

| Streamlit | Interactive dashboard |

| FastAPI | Backend API |

| DuckDB | Analytical database |

| Ollama | Local LLM execution |

| Qwen2.5-Coder | Natural language to SQL |

| Pandas | Data processing |

| Altair | Data visualization |

| Pytest | Automated testing |



\## Project Architecture



User Question → Streamlit UI → FastAPI Backend → Ollama LLM → SQL Validation → DuckDB → Business Insights → Streamlit Results



\## Project Structure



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

├── tests/

├── ui.py

├── requirements.txt

├── README.md

└── .gitignore

```



\## Installation and Setup



\### 1. Clone the repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

cd ask-your-data

```



\### 2. Create a virtual environment



```bash

python -m venv venv

```



Activate it on Windows:



```powershell

.\\venv\\Scripts\\Activate.ps1

```



\### 3. Install dependencies



```bash

pip install -r requirements.txt

```



\### 4. Install Ollama



Download Ollama from:



https://ollama.com/



Pull the required model:



```bash

ollama pull qwen2.5-coder:3b

```



\### 5. Start the FastAPI backend



```bash

python -m uvicorn app.main:app --reload

```



Backend URL:



http://127.0.0.1:8000



\### 6. Start the Streamlit dashboard



Open another terminal, activate the virtual environment, and run:



```bash

python -m streamlit run ui.py

```



Dashboard URL:



http://localhost:8501



\## Example Questions



Users can ask questions such as:



\- Which product category has the highest total sales?

\- Which region generates the highest profit?

\- Compare total sales and total profit for West and East.

\- Show monthly sales for the West region.

\- What about its average profit?



\## Automated Testing



Run the test suite:



```bash

python -m pytest -v

```



The project includes tests for SQL generation, API endpoints, and SQL validation.



\## Future Enhancements



\- Advanced conversational analytics

\- More business performance metrics

\- Improved query optimization

\- Additional data source integrations

\- Cloud deployment



\## Author



\*\*Nazma Shaik\*\*



AI | Python | SQL | Data Analytics | Generative AI



