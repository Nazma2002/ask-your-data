
from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / "data" / "superstore.duckdb"


def get_connection():
    if not DB_FILE.exists():
        raise FileNotFoundError("Database file not found.")

    return duckdb.connect(str(DB_FILE), read_only=True)


def run_query(sql: str):
    connection = get_connection()

    try:
        result = connection.execute(sql).fetchdf()
        return result
    finally:
        connection.close()

