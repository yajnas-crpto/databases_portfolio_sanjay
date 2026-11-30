"""Interleaved SQLite-versus-DuckDB Parquet analytical benchmarks."""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import time
from pathlib import Path
from typing import Callable

import duckdb
import sqlite3

try:
    from ._common import (
        DASHBOARD_DUCKDB, DASHBOARD_SQLITE, HISTORY_DB, MONTHLY_DUCKDB, MONTHLY_SQLITE,
        PARQUET, RESULTS, environment, normalized_rows, quote_parquet_query,
    )
except ImportError:
    from _common import (
        DASHBOARD_DUCKDB, DASHBOARD_SQLITE, HISTORY_DB, MONTHLY_DUCKDB, MONTHLY_SQLITE,
        PARQUET, RESULTS, environment, normalized_rows, quote_parquet_query,
    )


def _timed(query: Callable[[], list[tuple]]) -> float:
    started = time.perf_counter_ns()
    query()
    return (time.perf_counter_ns() - started) / 1_000_000


def _stats(samples: list[float]) -> dict[str, float]:
    return {
        "median_ms": round(statistics.median(samples), 3),
        "min_ms": round(min(samples), 3),
        "max_ms": round(max(samples), 3),
    }


def run_race(history_db: Path = HISTORY_DB, parquet: Path = PARQUET,
             output_dir: Path = RESULTS, runs: int = 7) -> dict[str, object]:
    if runs < 5:
        raise ValueError("Use at least five measured runs per query and engine")
    history_db, parquet = history_db.resolve(), parquet.resolve()
    for item in (history_db, parquet):
        if not item.is_file():
            raise FileNotFoundError(f"Required Module 6a input does not exist: {item}")
    output_dir.mkdir(parents=True, exist_ok=True)

    sqlite = sqlite3.connect(f"file:{history_db.as_posix()}?mode=ro", uri=True)
    duck = duckdb.connect()
    sources = {
        "dashboard": (
            DASHBOARD_SQLITE,
            quote_parquet_query(DASHBOARD_DUCKDB, parquet),
        ),
        "monthly": (
            MONTHLY_SQLITE,
            quote_parquet_query(MONTHLY_DUCKDB, parquet),
        ),
    }
    details: dict[str, object] = {}
    try:
        for name, (sqlite_sql, duck_sql) in sources.items():
            sqlite_query = lambda sql=sqlite_sql: sqlite.execute(sql).fetchall()
            duck_query = lambda sql=duck_sql: duck.execute(sql).fetchall()
            sqlite_result = sorted(normalized_rows(sqlite_query()))
            duck_result = sorted(normalized_rows(duck_query()))
            if sqlite_result != duck_result:
                raise AssertionError(f"{name} results differ between SQLite and DuckDB")
            # Untimed warm-up, then alternate which engine runs first on each pair.
            sqlite_query()
            duck_query()
            sqlite_samples: list[float] = []
            duck_samples: list[float] = []
            for iteration in range(runs):
                order = (
                    (("sqlite", sqlite_query), ("duckdb", duck_query))
                    if iteration % 2 == 0
                    else (("duckdb", duck_query), ("sqlite", sqlite_query))
                )
                for engine_name, function in order:
                    elapsed = _timed(function)
                    (sqlite_samples if engine_name == "sqlite" else duck_samples).append(elapsed)
            sqlite_stats, duck_stats = _stats(sqlite_samples), _stats(duck_samples)
            details[name] = {
                "equivalent": True,
                "result_rows": len(sqlite_result),
                "runs_per_engine": runs,
                "sqlite": {**sqlite_stats, "samples_ms": [round(x, 3) for x in sqlite_samples]},
                "duckdb_parquet": {**duck_stats, "samples_ms": [round(x, 3) for x in duck_samples]},
                "speedup_sqlite_median_over_duckdb_median": round(
                    sqlite_stats["median_ms"] / duck_stats["median_ms"], 3
                ) if duck_stats["median_ms"] else None,
            }
    finally:
        sqlite.close()
        duck.close()

    runtime = environment()
    payload = {
        "method": "one warm-up per engine; alternating engine order; fetchall included",
        "environment": runtime,
        "history_db_bytes": history_db.stat().st_size,
        "parquet_bytes": parquet.stat().st_size,
        "queries": details,
    }
    json_path = output_dir / "sqlite-vs-duckdb.json"
    csv_path = output_dir / "sqlite-vs-duckdb.csv"
    json_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=[
            "query", "engine", "result_rows", "runs", "median_ms", "min_ms", "max_ms",
            "speedup_sqlite_over_duckdb", "samples_ms", "python", "sqlite", "duckdb",
            "platform", "processor",
        ])
        writer.writeheader()
        for query_name, row in details.items():
            for engine in ("sqlite", "duckdb_parquet"):
                metrics = row[engine]
                writer.writerow({
                    "query": query_name,
                    "engine": engine,
                    "result_rows": row["result_rows"],
                    "runs": runs,
                    "median_ms": metrics["median_ms"],
                    "min_ms": metrics["min_ms"],
                    "max_ms": metrics["max_ms"],
                    "speedup_sqlite_over_duckdb": row["speedup_sqlite_median_over_duckdb_median"],
                    "samples_ms": json.dumps(metrics["samples_ms"]),
                    **runtime,
                })
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=7)
    parser.add_argument("--history-db", type=Path, default=HISTORY_DB)
    parser.add_argument("--parquet", type=Path, default=PARQUET)
    args = parser.parse_args()
    payload = run_race(args.history_db, args.parquet, runs=args.runs)
    for query, result in payload["queries"].items():
        print(query, json.dumps(result))
    print(f"Saved {RESULTS / 'sqlite-vs-duckdb.csv'} and JSON; equivalence checks: PASS")


if __name__ == "__main__":
    main()
