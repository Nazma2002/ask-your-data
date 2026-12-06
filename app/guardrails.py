
import re


def validate_sql(sql: str) -> tuple[bool, str]:
    """
    Allow only safe, read-only SELECT queries.
    """

    if not sql or not sql.strip():
        return False, "SQL query cannot be empty."

    query = sql.strip()

    # Remove SQL comments
    query = re.sub(r"--.*?$", "", query, flags=re.MULTILINE)
    query = re.sub(r"/\*.*?\*/", "", query, flags=re.DOTALL)
    query = query.strip()

    if not query:
        return False, "SQL query cannot be empty."

    # Allow only one SQL statement
    cleaned_query = query.rstrip(";").strip()

    if ";" in cleaned_query:
        return False, "Multiple SQL statements are not allowed."

    # Only SELECT queries are allowed
    if not re.match(r"(?is)^SELECT\b", cleaned_query):
        return False, "Only SELECT queries are allowed."

    # Block dangerous SQL keywords
    blocked_keywords = [
        "INSERT", "UPDATE", "DELETE", "DROP",
        "ALTER", "CREATE", "TRUNCATE",
        "REPLACE", "ATTACH", "DETACH",
        "COPY", "EXPORT", "IMPORT",
        "INSTALL", "LOAD", "CALL", "PRAGMA",
        "SET", "RESET", "EXECUTE"
    ]

    pattern = r"\b(" + "|".join(blocked_keywords) + r")\b"

    if re.search(pattern, cleaned_query, flags=re.IGNORECASE):
        return False, "Query contains a restricted SQL operation."

    return True, "SQL query is safe."
