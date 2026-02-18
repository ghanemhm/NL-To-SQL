from datetime import datetime

from pydantic import BaseModel


# ── Request bodies ────────────────────────────────────────────────────────────

class QueryRequest(BaseModel):
    question: str
    dataset: str  # "sales" | "marketing" | "users"  (used to scope schema)
    improve_context: str | None = None  # extra refinement for "improve this query"


# ── Response bodies ───────────────────────────────────────────────────────────

class DebugInfo(BaseModel):
    prompt: str
    raw_response: str
    validated_sql: str


class QueryResponse(BaseModel):
    id: int
    question: str
    dataset: str
    sql: str
    explanation: str
    columns: list[str]
    rows: list[list]
    row_count: int
    execution_time_ms: float
    chart_type: str
    chart_config: dict
    debug: DebugInfo | None = None
    created_at: datetime


class HistoryItem(BaseModel):
    id: int
    question: str
    dataset: str
    generated_sql: str
    explanation: str | None
    execution_time_ms: float | None
    row_count: int | None
    chart_type: str | None
    created_at: datetime


class SchemaColumn(BaseModel):
    name: str
    type: str
    nullable: bool


class SchemaResponse(BaseModel):
    tables: dict[str, list[SchemaColumn]]


class ErrorResponse(BaseModel):
    detail: str
