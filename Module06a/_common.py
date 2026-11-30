"""Shared paths, queries, and validation helpers for Module 6a."""

from __future__ import annotations

import platform
import sqlite3
import sys
from decimal import Decimal
from pathlib import Path
from typing import Any

import duckdb

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SOURCE_DB = ROOT / "Module05" / "normalize.db"
HISTORY_DB = HERE / "history.db"
SOURCE_CSV = HERE / "report_jobpart.csv"
PARQUET = HERE / "report_history.parquet"
ZSTD_PARQUET = HERE / "report_zstd.parquet"
RESULTS = HERE / "benchmark-results"
EXPECTED_SOURCE_ROWS = 200_000
QUARTERS = 10
DAYS_PER_QUARTER = 91

DASHBOARD_SQLITE = """
SELECT machine_id, site, technician, SUM(part_price) AS cost
FROM report_history
WHERE done_on >= '2026-01-01'
GROUP BY machine_id, site, technician
"""
DASHBOARD_DUCKDB = """
SELECT machine_id, site, technician, SUM(part_price) AS cost
FROM read_parquet({path})
WHERE done_on >= DATE '2026-01-01'
GROUP BY machine_id, site, technician
"""
MONTHLY_SQLITE = """
SELECT strftime('%Y-%m', done_on) AS month, machine_id,
       COUNT(*) AS job_parts, SUM(part_price) AS cost
FROM report_history
GROUP BY month, machine_id
ORDER BY month, machine_id
"""
MONTHLY_DUCKDB = """
SELECT strftime(CAST(done_on AS DATE), '%Y-%m') AS month, machine_id,
       COUNT(*) AS job_parts, SUM(part_price) AS cost
FROM read_parquet({path})
GROUP BY month, machine_id
ORDER BY month, machine_id
"""


def sql_literal(value: str | Path) -> str:
    """Return a safely quoted SQL string literal for a locally generated path."""
    return "'" + str(value).replace("'", "''") + "'"


def require_pipeline_inputs() -> None:
    missing = [str(path) for path in (HISTORY_DB, PARQUET) if not path.is_file()]
    if missing:
        raise FileNotFoundError(
            "Module 6a inputs are missing: " + ", ".join(missing)
            + ". Run prepare.py and to_parquet.py first."
        )


def quote_parquet_query(template: str, parquet_path: Path = PARQUET) -> str:
    return template.format(path=sql_literal(parquet_path))


def normalized_rows(rows: list[tuple[Any, ...]]) -> list[tuple[Any, ...]]:
    """Normalize DB-API date/decimal-like values to comparable Python values."""
    result = []
    for row in rows:
        normalized = []
        for value in row:
            if isinstance(value, (Decimal, float)):
                normalized.append(round(float(value), 2))
            elif hasattr(value, "isoformat") and not isinstance(value, str):
                normalized.append(value.isoformat())
            else:
                normalized.append(value)
        result.append(tuple(normalized))
    return result


def dashboard_rows_sqlite(path: Path = HISTORY_DB) -> list[tuple[Any, ...]]:
    with sqlite3.connect(path) as connection:
        return connection.execute(DASHBOARD_SQLITE).fetchall()


def dashboard_rows_duckdb(path: Path = PARQUET) -> list[tuple[Any, ...]]:
    with duckdb.connect() as connection:
        return connection.execute(quote_parquet_query(DASHBOARD_DUCKDB, path)).fetchall()


def monthly_rows_sqlite(path: Path = HISTORY_DB) -> list[tuple[Any, ...]]:
    with sqlite3.connect(path) as connection:
        return connection.execute(MONTHLY_SQLITE).fetchall()


def monthly_rows_duckdb(path: Path = PARQUET) -> list[tuple[Any, ...]]:
    with duckdb.connect() as connection:
        return connection.execute(quote_parquet_query(MONTHLY_DUCKDB, path)).fetchall()


def environment() -> dict[str, str]:
    return {
        "python": sys.version.split()[0],
        "sqlite": sqlite3.sqlite_version,
        "duckdb": duckdb.__version__,
        "platform": platform.platform(),
        "processor": platform.processor() or platform.machine(),
    }
