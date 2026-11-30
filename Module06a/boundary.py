"""Measure small transactional operations in SQLite and DuckDB."""

from __future__ import annotations

import argparse
import csv
import json
import platform
import sqlite3
import statistics
import time
from pathlib import Path

import duckdb

try:
    from ._common import RESULTS, environment
except ImportError:
    from _common import RESULTS, environment

N = 1_000
RUNS = 7


def _measure(engine: str, runs: int = RUNS, row_count: int = N) -> dict[str, list[float]]:
    results = {name: [] for name in ("single_row_inserts", "repeated_inserts", "point_lookups", "small_selective_query")}
    expected = [(i, f"k{i}", i * 1.5) for i in range(row_count)]
    for _ in range(runs):
        con = sqlite3.connect(":memory:") if engine == "sqlite" else duckdb.connect()
        try:
            con.execute("CREATE TABLE single_rows(id INTEGER PRIMARY KEY, k TEXT, v DOUBLE)")
            con.execute("BEGIN TRANSACTION")
            start = time.perf_counter_ns()
            for record in expected:
                con.execute("INSERT INTO single_rows VALUES (?, ?, ?)", record)
            con.commit()
            results["single_row_inserts"].append((time.perf_counter_ns() - start) / 1_000_000)
            if con.execute("SELECT COUNT(*) FROM single_rows").fetchone()[0] != row_count:
                raise AssertionError(f"{engine} single inserts lost rows")

            con.execute("CREATE TABLE repeated_rows(id INTEGER PRIMARY KEY, k TEXT, v DOUBLE)")
            con.execute("BEGIN TRANSACTION")
            start = time.perf_counter_ns()
            con.executemany("INSERT INTO repeated_rows VALUES (?, ?, ?)", expected)
            con.commit()
            results["repeated_inserts"].append((time.perf_counter_ns() - start) / 1_000_000)
            if con.execute("SELECT COUNT(*) FROM repeated_rows").fetchone()[0] != row_count:
                raise AssertionError(f"{engine} repeated inserts lost rows")

            point_sql = "SELECT v FROM repeated_rows WHERE id = ?"
            start = time.perf_counter_ns()
            for i in range(row_count):
                value = con.execute(point_sql, (i,)).fetchone()
                if value is None or abs(float(value[0]) - i * 1.5) > 1e-9:
                    raise AssertionError(f"{engine} point lookup mismatch at {i}")
            results["point_lookups"].append((time.perf_counter_ns() - start) / 1_000_000)

            selective_sql = "SELECT id, k, v FROM repeated_rows WHERE id BETWEEN ? AND ? ORDER BY id"
            expected_selective = expected[-10:]
            start = time.perf_counter_ns()
            selective = con.execute(selective_sql, (row_count - 10, row_count - 1)).fetchall()
            if [tuple(row) for row in selective] != expected_selective:
                raise AssertionError(f"{engine} selective result mismatch")
            results["small_selective_query"].append((time.perf_counter_ns() - start) / 1_000_000)
        finally:
            con.close()
    return results


def run_boundary(runs: int = RUNS, row_count: int = N,
                 output_dir: Path = RESULTS) -> dict[str, object]:
    if runs < 5:
        raise ValueError("Use at least five repeated runs for boundary measurements")
    output_dir.mkdir(parents=True, exist_ok=True)
    values = {engine: _measure(engine, runs, row_count) for engine in ("sqlite", "duckdb")}
    summary: dict[str, object] = {}
    for workload in values["sqlite"]:
        summary[workload] = {}
        for engine in values:
            samples = values[engine][workload]
            summary[workload][engine] = {
                "median_ms": round(statistics.median(samples), 3),
                "min_ms": round(min(samples), 3),
                "max_ms": round(max(samples), 3),
                "samples_ms": [round(value, 3) for value in samples],
            }
    report = {
        "environment": environment(),
        "method": "fresh in-memory tables per run; identical records; explicit transaction per insert workload; result validation included",
        "rows": row_count,
        "runs": runs,
        "results": summary,
        "interpretation": "Machine-specific OLTP evidence; timings include Python DB-API calls and are not universal engine rankings.",
    }
    (output_dir / "boundary-results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    with (output_dir / "boundary-results.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["workload", "engine", "rows", "runs", "median_ms", "min_ms", "max_ms", "samples_ms"])
        writer.writeheader()
        for workload, engines in summary.items():
            for engine, stats in engines.items():
                writer.writerow({"workload": workload, "engine": engine, "rows": row_count,
                                 "runs": runs, **{key: stats[key] for key in ("median_ms", "min_ms", "max_ms")},
                                 "samples_ms": json.dumps(stats["samples_ms"])})
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=RUNS)
    parser.add_argument("--rows", type=int, default=N)
    args = parser.parse_args()
    result = run_boundary(args.runs, args.rows)
    print(json.dumps(result, indent=2))
    print(f"Saved boundary CSV under {RESULTS}")


if __name__ == "__main__":
    main()
