"""
Auto-detect the most appropriate chart type from query results.

Logic:
  - line  → one date/time column + one numeric column
  - pie   → exactly two columns (label + numeric) with ≤ 10 rows
  - bar   → one categorical column + one numeric column with ≤ 50 rows
  - table → everything else
"""

from __future__ import annotations

DATE_LIKE_KEYWORDS = {"date", "time", "month", "year", "week", "day", "period"}
NUMERIC_TYPES = {"int", "float", "decimal", "numeric", "double", "number", "bigint"}


def _looks_date(col_name: str) -> bool:
    lower = col_name.lower()
    return any(kw in lower for kw in DATE_LIKE_KEYWORDS)


def _looks_numeric(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def infer_chart_type(
    columns: list[str],
    rows: list[list],
) -> str:
    if not rows or not columns:
        return "table"

    sample = rows[0]
    n_cols = len(columns)

    # Identify column roles from first row
    date_cols = [i for i, col in enumerate(columns) if _looks_date(col)]
    numeric_cols = [i for i, _ in enumerate(sample) if _looks_numeric(sample[i])]
    non_numeric_cols = [i for i in range(n_cols) if i not in numeric_cols]

    # line chart: has a date-like column + at least one numeric
    if date_cols and numeric_cols:
        return "line"

    # pie chart: exactly 2 columns, one label + one numeric, ≤ 10 rows
    if n_cols == 2 and len(numeric_cols) == 1 and len(non_numeric_cols) == 1 and len(rows) <= 10:
        return "pie"

    # bar chart: one non-numeric (label) + one or more numeric columns, ≤ 50 rows
    if non_numeric_cols and numeric_cols and len(rows) <= 50:
        return "bar"

    return "table"


def build_chart_config(
    chart_type: str,
    columns: list[str],
    rows: list[list],
) -> dict:
    """
    Return a Recharts-friendly config dict for the frontend to consume.
    """
    if chart_type == "table" or not rows:
        return {}

    sample = rows[0]
    numeric_cols = [i for i, _ in enumerate(sample) if _looks_numeric(sample[i])]
    non_numeric_cols = [i for i in range(len(columns)) if i not in numeric_cols]

    x_index = non_numeric_cols[0] if non_numeric_cols else 0
    value_indices = numeric_cols if numeric_cols else [i for i in range(len(columns)) if i != x_index]

    data = [
        {columns[i]: row[i] for i in range(len(columns))}
        for row in rows
    ]

    return {
        "dataKey": columns[x_index],
        "valueKeys": [columns[i] for i in value_indices],
        "data": data,
    }
