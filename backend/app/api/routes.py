from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.schemas import (
    HistoryItem,
    QueryRequest,
    QueryResponse,
    SchemaColumn,
    SchemaResponse,
    DebugInfo,
)
from app.config import settings
from app.db.database import execute_user_query, get_db, get_schema_info
from app.db.models import QueryHistory
from app.services.chart_inference import build_chart_config, infer_chart_type
from app.services.sql_generator import generate_sql
from app.services.sql_validator import SQLValidationError, validate_sql

router = APIRouter(prefix="/api")


@router.post("/query", response_model=QueryResponse)
def run_query(body: QueryRequest, db: Session = Depends(get_db)):
    """Generate SQL from a natural language question and execute it."""
    if not body.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    schema = get_schema_info()

    # 1. Generate SQL via LLM
    try:
        generated = generate_sql(
            question=body.question,
            schema=schema,
            improve_context=body.improve_context,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"LLM error: {exc}") from exc

    # 2. Validate / sanitize SQL
    try:
        safe_sql = validate_sql(generated["sql"])
    except SQLValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    # 3. Execute query
    try:
        columns, rows, elapsed_ms = execute_user_query(safe_sql)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"SQL execution error: {exc}") from exc

    # 4. Infer chart type
    chart_type = infer_chart_type(columns, rows)
    chart_config = build_chart_config(chart_type, columns, rows)

    # 5. Persist to history
    record = QueryHistory(
        question=body.question,
        dataset=body.dataset,
        generated_sql=safe_sql,
        explanation=generated["explanation"],
        execution_time_ms=elapsed_ms,
        row_count=len(rows),
        chart_type=chart_type,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    debug = None
    if settings.debug_mode:
        debug = DebugInfo(
            prompt=generated["raw_prompt"],
            raw_response=generated["raw_response"],
            validated_sql=safe_sql,
        )

    return QueryResponse(
        id=record.id,
        question=body.question,
        dataset=body.dataset,
        sql=safe_sql,
        explanation=generated["explanation"],
        columns=columns,
        rows=rows,
        row_count=len(rows),
        execution_time_ms=elapsed_ms,
        chart_type=chart_type,
        chart_config=chart_config,
        debug=debug,
        created_at=record.created_at,
    )


@router.get("/history", response_model=list[HistoryItem])
def get_history(limit: int = 50, db: Session = Depends(get_db)):
    """Return the most recent query history entries."""
    records = (
        db.query(QueryHistory)
        .order_by(QueryHistory.created_at.desc())
        .limit(min(limit, 200))
        .all()
    )
    return [
        HistoryItem(
            id=r.id,
            question=r.question,
            dataset=r.dataset,
            generated_sql=r.generated_sql,
            explanation=r.explanation,
            execution_time_ms=r.execution_time_ms,
            row_count=r.row_count,
            chart_type=r.chart_type,
            created_at=r.created_at,
        )
        for r in records
    ]


@router.get("/schema", response_model=SchemaResponse)
def get_schema():
    """Return the available tables and their columns."""
    raw = get_schema_info()
    return SchemaResponse(
        tables={
            table: [SchemaColumn(**col) for col in cols]
            for table, cols in raw.items()
        }
    )


@router.delete("/history/{history_id}", status_code=204)
def delete_history_item(history_id: int, db: Session = Depends(get_db)):
    record = db.get(QueryHistory, history_id)
    if not record:
        raise HTTPException(status_code=404, detail="History item not found.")
    db.delete(record)
    db.commit()
