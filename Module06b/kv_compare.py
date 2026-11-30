"""Compare shelve and SQLite for the same 50,000 session set/get operations."""

from __future__ import annotations

import argparse
import csv
import dbm
import json
import os
import platform
import shelve
import sqlite3
import statistics
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
N = 50_000
RUNS = 5


def _value(index: int) -> str:
    return f"user-{index % 100}:filter=city:{index % 4}"


def _one_run(root: Path, run_number: int, count: int) -> tuple[dict[str, float], dict[str, object]]:
    shelf_prefix = root / f"session-shelf-{run_number}"
    sqlite_path = root / f"session-sqlite-{run_number}.db"
    metrics: dict[str, float] = {}
    dbm_module = "unknown"

    start = time.perf_counter_ns()
    with shelve.open(str(shelf_prefix), flag="n", writeback=False) as store:
        dbm_module = type(store.dict).__module__
        for i in range(count):
            store[f"session-{i}"] = _value(i)
    metrics["shelve_write_set_s"] = (time.perf_counter_ns() - start) / 1e9

    start = time.perf_counter_ns()
    with shelve.open(str(shelf_prefix), flag="r", writeback=False) as store:
        for i in range(count):
            if store.get(f"session-{i}") != _value(i):
                raise AssertionError(f"shelve read-back mismatch at session-{i}")
    metrics["shelve_read_get_s"] = (time.perf_counter_ns() - start) / 1e9
    shelf_bytes = sum(path.stat().st_size for path in root.glob(shelf_prefix.name + "*") if path.is_file())
    actual_dbm = dbm.whichdb(str(shelf_prefix))

    conn = sqlite3.connect(sqlite_path)
    conn.execute(
        "CREATE TABLE session(k TEXT PRIMARY KEY, v TEXT NOT NULL, "
        "user_id INTEGER NOT NULL, filter_city INTEGER NOT NULL)"
    )
    start = time.perf_counter_ns()
    conn.execute("BEGIN")
    for i in range(count):
        conn.execute(
            "INSERT INTO session(k,v,user_id,filter_city) VALUES (?,?,?,?)",
            (f"session-{i}", _value(i), i % 100, i % 4),
        )
    conn.commit()
    metrics["sqlite_write_set_s"] = (time.perf_counter_ns() - start) / 1e9

    start = time.perf_counter_ns()
    for i in range(count):
        row = conn.execute("SELECT v FROM session WHERE k=?", (f"session-{i}",)).fetchone()
        if row is None or row[0] != _value(i):
            raise AssertionError(f"SQLite read-back mismatch at session-{i}")
    metrics["sqlite_read_get_s"] = (time.perf_counter_ns() - start) / 1e9
    cross_session = conn.execute(
        "SELECT filter_city, COUNT(*) FROM session GROUP BY filter_city ORDER BY filter_city"
    ).fetchall()
    expected_groups = [(city, sum(1 for i in range(count) if i % 4 == city)) for city in range(4)]
    if cross_session != expected_groups:
        raise AssertionError(f"SQLite cross-session query mismatch: {cross_session}")
    conn.close()
    metrics["shelve_total_s"] = metrics["shelve_write_set_s"] + metrics["shelve_read_get_s"]
    metrics["sqlite_total_s"] = metrics["sqlite_write_set_s"] + metrics["sqlite_read_get_s"]
    info = {
        "shelve_dbm_backend": dbm_module,
        "dbm_whichdb_result": actual_dbm,
        "shelve_storage_bytes": shelf_bytes,
        "sqlite_storage_bytes": sqlite_path.stat().st_size,
        "sqlite_sessions_by_city": cross_session,
    }
    return metrics, info


def run_comparison(count: int = N, runs: int = RUNS,
                   output_dir: Path = RESULTS) -> dict[str, object]:
    if count < 1 or runs < 3:
        raise ValueError("Require at least one session and three measured runs")
    output_dir.mkdir(parents=True, exist_ok=True)
    all_metrics: dict[str, list[float]] = {}
    details = []
    with tempfile.TemporaryDirectory(prefix="module06b-kv-") as temporary:
        root = Path(temporary)
        for run_number in range(runs):
            metrics, info = _one_run(root, run_number, count)
            for key, value in metrics.items():
                all_metrics.setdefault(key, []).append(value)
            details.append({"run": run_number + 1, "timings_s": metrics, **info})
    summary = {
        key: {
            "median_s": round(statistics.median(values), 6),
            "min_s": round(min(values), 6),
            "max_s": round(max(values), 6),
            "samples_s": [round(value, 6) for value in values],
        }
        for key, values in all_metrics.items()
    }
    report: dict[str, object] = {
        "sessions_per_run": count,
        "runs": runs,
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "dbm_whichdb_observed": details[-1]["dbm_whichdb_result"],
            "dbm_backend_observed": details[-1]["shelve_dbm_backend"],
        },
        "primary_measurements": {
            "shelve_write_set_s": summary["shelve_write_set_s"],
            "shelve_read_get_s": summary["shelve_read_get_s"],
            "sqlite_write_set_s": summary["sqlite_write_set_s"],
            "sqlite_read_get_s": summary["sqlite_read_get_s"],
        },
        "statistics": summary,
        "storage_median_bytes": {
            "shelve": int(statistics.median([item["shelve_storage_bytes"] for item in details])),
            "sqlite": int(statistics.median([item["sqlite_storage_bytes"] for item in details])),
        },
        "sqlite_cross_session_query": details[-1]["sqlite_sessions_by_city"],
        "value_equivalence": "PASS for every key in every run",
        "shelve_caveat": "shelve delegates to platform-specific dbm backends; file layout and timing vary by Python build and OS.",
        "method": "same generated keys and values; individual sets/gets in both; SQLite writes enclosed in one transaction; get timings include value validation.",
        "run_details": details,
    }
    (output_dir / "kv-results.json").write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")
    with (output_dir / "kv-results.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["measurement", "median_s", "min_s", "max_s", "samples_s"])
        writer.writeheader()
        for name, stats in summary.items():
            writer.writerow({"measurement": name, **{key: stats[key] for key in ("median_s", "min_s", "max_s")},
                             "samples_s": json.dumps(stats["samples_s"])})
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=RUNS)
    parser.add_argument("--sessions", type=int, default=N)
    args = parser.parse_args()
    result = run_comparison(args.sessions, args.runs)
    print("Primary measurements (median; seconds):")
    for name, stats in result["primary_measurements"].items():
        print(f"  {name}: {stats['median_s']:.6f} [{stats['min_s']:.6f}, {stats['max_s']:.6f}]")
    print("Backend:", result["environment"]["dbm_backend_observed"])
    print("Storage bytes:", result["storage_median_bytes"])
    print(f"Saved CSV and JSON under {RESULTS}")


if __name__ == "__main__":
    main()
