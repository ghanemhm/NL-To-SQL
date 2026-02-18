from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def execute_user_query(sql: str) -> tuple[list[str], list[list], float]:
    """Execute a read-only SQL query and return (columns, rows, elapsed_ms)."""
    import time

    with engine.connect() as conn:
        start = time.perf_counter()
        result = conn.execute(text(sql))
        elapsed_ms = (time.perf_counter() - start) * 1000
        columns = list(result.keys())
        rows = [list(row) for row in result.fetchall()]
    return columns, rows, round(elapsed_ms, 2)


def get_schema_info() -> dict[str, list[dict]]:
    """Return {table_name: [{name, type, nullable}]} for whitelisted tables."""
    from app.services.sql_validator import WHITELISTED_TABLES

    schema: dict[str, list[dict]] = {}
    with engine.connect() as conn:
        for table in WHITELISTED_TABLES:
            result = conn.execute(
                text(
                    """
                    SELECT column_name, data_type, is_nullable
                    FROM information_schema.columns
                    WHERE table_name = :table AND table_schema = 'public'
                    ORDER BY ordinal_position
                    """
                ),
                {"table": table},
            )
            schema[table] = [
                {"name": row[0], "type": row[1], "nullable": row[2] == "YES"}
                for row in result
            ]
    return schema
