"""
Builds the schema-aware prompt and calls the LLM provider to generate SQL.
Returns structured output: sql, explanation, raw_prompt, raw_response.
"""

import json
import re

from app.services.llm_provider import llm_provider

SYSTEM_PROMPT = """You are an expert SQL analyst. Given a PostgreSQL database schema and a user \
question, generate a safe, readable SQL query.

Rules:
- ONLY use SELECT statements. Never use DROP, DELETE, UPDATE, INSERT, CREATE, ALTER, or TRUNCATE.
- ONLY reference tables from the schema provided.
- Use proper PostgreSQL syntax with clear column aliases.
- LIMIT results to at most 500 rows unless a smaller LIMIT makes more sense for the question.
- Write the SQL on a single line (no literal newlines inside the query).

Respond with ONLY a valid JSON object — no markdown fences, no extra text:
{
  "sql": "SELECT ...",
  "explanation": "One or two sentences explaining what this query does and why."
}"""


def _build_schema_block(schema: dict[str, list[dict]]) -> str:
    lines = []
    for table, columns in schema.items():
        col_strs = ", ".join(
            f"{c['name']} {c['type'].upper()}{'?' if c['nullable'] else ''}"
            for c in columns
        )
        lines.append(f"  {table}({col_strs})")
    return "\n".join(lines)


def _extract_json(text: str) -> dict:
    """Robustly extract a JSON object from LLM output."""
    # Strip markdown fences if present
    text = re.sub(r"```(?:json)?", "", text).strip()

    # Find first { ... }
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError(f"No JSON object found in LLM response: {text!r}")
    json_str = match.group()

    # First attempt: standard parse
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        pass

    # Fallback: escape literal control characters only inside string values
    def escape_string_value(m: re.Match) -> str:
        return m.group(0).replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")

    cleaned = re.sub(r'"((?:[^"\\]|\\.)*)"', escape_string_value, json_str, flags=re.DOTALL)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Last resort: extract sql and explanation directly with regex
    sql_match = re.search(r'"sql"\s*:\s*"((?:[^"\\]|\\.)*)"', json_str, re.DOTALL)
    exp_match = re.search(r'"explanation"\s*:\s*"((?:[^"\\]|\\.)*)"', json_str, re.DOTALL)
    if sql_match:
        return {
            "sql": sql_match.group(1).replace("\\n", " ").replace("\n", " ").strip(),
            "explanation": exp_match.group(1) if exp_match else "",
        }

    raise ValueError(f"Could not parse LLM response: {text!r}")


def generate_sql(
    question: str,
    schema: dict[str, list[dict]],
    improve_context: str | None = None,
) -> dict:
    """
    Returns:
        {
            "sql": str,
            "explanation": str,
            "raw_prompt": str,
            "raw_response": str,
        }
    """
    schema_block = _build_schema_block(schema)
    user_message = f"Database schema:\n{schema_block}\n\nUser question: {question}"
    if improve_context:
        user_message += f"\n\nAdditional context / refinement: {improve_context}"

    raw_response = llm_provider.complete(system=SYSTEM_PROMPT, user=user_message)

    parsed = _extract_json(raw_response)
    if "sql" not in parsed:
        raise ValueError(f"LLM response missing 'sql' key: {parsed}")

    return {
        "sql": parsed["sql"].strip(),
        "explanation": parsed.get("explanation", ""),
        "raw_prompt": f"[SYSTEM]\n{SYSTEM_PROMPT}\n\n[USER]\n{user_message}",
        "raw_response": raw_response,
    }
