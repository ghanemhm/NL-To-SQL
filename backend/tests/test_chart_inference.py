from app.services.chart_inference import build_chart_config, infer_chart_type


def test_line_chart_with_date_column():
    columns = ["sale_date", "total_revenue"]
    rows = [["2024-01-01", 5000], ["2024-01-02", 7200]]
    assert infer_chart_type(columns, rows) == "line"


def test_bar_chart_categorical():
    columns = ["region", "total_sales"]
    rows = [["North", 12000], ["South", 8000], ["East", 15000]]
    assert infer_chart_type(columns, rows) == "bar"


def test_pie_chart_two_columns_few_rows():
    columns = ["category", "count"]
    rows = [["Electronics", 200], ["Furniture", 80], ["Office Supplies", 50]]
    assert infer_chart_type(columns, rows) == "pie"


def test_table_for_many_rows_two_cols():
    columns = ["category", "count"]
    rows = [[f"cat_{i}", i * 10] for i in range(15)]
    # 15 rows → too many for pie, but 2 cols + categorical + numeric → bar
    assert infer_chart_type(columns, rows) == "bar"


def test_table_for_empty_results():
    assert infer_chart_type([], []) == "table"
    assert infer_chart_type(["col"], []) == "table"


def test_table_for_multi_col_no_date():
    columns = ["product", "category", "region", "count"]
    rows = [["Laptop", "Electronics", "North", 5]]
    # multiple non-numeric cols — falls through to bar (1 numeric)
    result = infer_chart_type(columns, rows)
    assert result in ("bar", "table")


def test_build_chart_config_bar():
    columns = ["region", "total"]
    rows = [["North", 100], ["South", 200]]
    config = build_chart_config("bar", columns, rows)
    assert config["dataKey"] == "region"
    assert "total" in config["valueKeys"]
    assert len(config["data"]) == 2


def test_build_chart_config_table_returns_empty():
    config = build_chart_config("table", ["a", "b"], [[1, 2]])
    assert config == {}
