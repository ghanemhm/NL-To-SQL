"""
SQL safety guardrails.
Blocks all mutating / DDL statements and restricts to whitelisted tables.
"""

import re

BLOCKED_KEYWORDS = {
    "DROP", "DELETE", "UPDATE", "INSERT", "CREATE", "ALTER",
    "TRUNCATE", "GRANT", "REVOKE", "EXECUTE", "EXEC",
    "INTO", "REPLACE", "MERGE", "CALL", "DO",
}

WHITELISTED_TABLES = {"sales", "users", "marketing", "employees"}


class SQLValidationError(ValueError):
    pass


def _tokenize(sql: str) -> list[str]:
    return re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b", sql.upper())


def validate_sql(sql: str) -> str:
    """
    Validate and return cleaned SQL, or raise SQLValidationError.
    """
    cleaned = sql.strip().rstrip(";")

    # Must be a SELECT statement
    tokens = _tokenize(cleaned)
    if not tokens or tokens[0] != "SELECT":
        raise SQLValidationError(
            "Only SELECT statements are permitted."
        )

    # Block dangerous keywords anywhere in the query
    blocked_found = BLOCKED_KEYWORDS.intersection(set(tokens))
    # "INTO" is blocked except it can appear in SELECT ... INTO — but we
    # already require SELECT at position 0, so any INTO is suspicious.
    if blocked_found:
        raise SQLValidationError(
            f"Query contains forbidden keyword(s): {', '.join(sorted(blocked_found))}"
        )

    # Ensure query only references whitelisted tables.
    # Strip parenthesized expressions first so that FROM inside functions like
    # EXTRACT(MONTH FROM sale_date) or INTERVAL '1 day' is not mistaken for a
    # table reference.
    sql_for_table_check = cleaned
    for _ in range(10):
        stripped = re.sub(r'\([^()]*\)', '()', sql_for_table_check)
        if stripped == sql_for_table_check:
            break
        sql_for_table_check = stripped

    table_pattern = re.compile(
        r"\b(?:FROM|JOIN)\s+([a-zA-Z_][a-zA-Z0-9_]*)", re.IGNORECASE
    )
    referenced_tables = {m.group(1).lower() for m in table_pattern.finditer(sql_for_table_check)}

    # Extract CTE names (WITH cte_name AS (...)) so they are not flagged as tables
    cte_pattern = re.compile(r'\b([a-zA-Z_][a-zA-Z0-9_]*)\s+AS\s*\(', re.IGNORECASE)
    cte_names = {m.group(1).lower() for m in cte_pattern.finditer(cleaned)}

    disallowed = referenced_tables - WHITELISTED_TABLES - cte_names
    if disallowed:
        raise SQLValidationError(
            f"Query references disallowed table(s): {', '.join(sorted(disallowed))}. "
            f"Allowed tables: {', '.join(sorted(WHITELISTED_TABLES))}"
        )

    # Enforce a row limit
    if "LIMIT" not in tokens:
        cleaned = f"{cleaned} LIMIT 1000"

    return cleaned
