"""Check that dashboard reads use an independent DuckDB result set."""

import duckdb
from app import _shared


def test_query_keeps_connection_result_intact(tmp_path, monkeypatch):
    path = str(tmp_path / "dashboard.duckdb")
    with duckdb.connect(path) as warehouse:
        warehouse.execute("CREATE TABLE sample AS SELECT 42 AS marker")

    with duckdb.connect(path, read_only=True) as warehouse:
        monkeypatch.setattr(_shared, "_connection", lambda: warehouse)
        _shared.query.clear()
        try:
            warehouse.execute("SELECT 99")
            result = _shared.query("SELECT marker FROM sample WHERE marker = ?", (42,))

            assert result["marker"].tolist() == [42]
            assert warehouse.fetchone() == (99,)
        finally:
            _shared.query.clear()
