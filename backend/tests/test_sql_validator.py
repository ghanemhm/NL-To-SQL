import pytest

from app.services.sql_validator import SQLValidationError, validate_sql


def test_valid_select():
    sql = "SELECT * FROM sales"
    result = validate_sql(sql)
    assert result.startswith("SELECT")
    assert "LIMIT" in result.upper()


def test_auto_adds_limit():
    result = validate_sql("SELECT product, amount FROM sales")
    assert "LIMIT 1000" in result.upper()


def test_existing_limit_preserved():
    sql = "SELECT * FROM sales LIMIT 10"
    result = validate_sql(sql)
    assert result.upper().count("LIMIT") == 1


def test_blocks_drop():
    with pytest.raises(SQLValidationError, match="forbidden keyword"):
        validate_sql("DROP TABLE sales")


def test_blocks_delete():
    with pytest.raises(SQLValidationError, match="forbidden keyword"):
        validate_sql("DELETE FROM sales WHERE 1=1")


def test_blocks_update():
    with pytest.raises(SQLValidationError, match="forbidden keyword"):
        validate_sql("UPDATE sales SET amount = 0")


def test_blocks_insert():
    with pytest.raises(SQLValidationError, match="forbidden keyword"):
        validate_sql("INSERT INTO sales (product) VALUES ('x')")


def test_blocks_non_select():
    with pytest.raises(SQLValidationError, match="Only SELECT"):
        validate_sql("TRUNCATE sales")


def test_blocks_disallowed_table():
    with pytest.raises(SQLValidationError, match="disallowed table"):
        validate_sql("SELECT * FROM pg_tables")


def test_allows_all_whitelisted_tables():
    for table in ("sales", "users", "marketing"):
        result = validate_sql(f"SELECT * FROM {table}")
        assert "SELECT" in result.upper()


def test_join_whitelisted_tables():
    sql = "SELECT s.product, u.name FROM sales s JOIN users u ON s.customer = u.name"
    result = validate_sql(sql)
    assert "SELECT" in result.upper()


def test_join_disallowed_table():
    with pytest.raises(SQLValidationError, match="disallowed table"):
        validate_sql("SELECT * FROM sales JOIN information_schema.tables ON true")
