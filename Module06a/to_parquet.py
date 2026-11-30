"""Expand the original 200k CSV tenfold into Snappy and zstd Parquet."""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import time
from pathlib import Path

import duckdb

try:
    from ._common import (
        DASHBOARD_DUCKDB, HISTORY_DB, MONTHLY_DUCKDB, PARQUET, QUARTERS, RESULTS,
        SOURCE_CSV, ZSTD_PARQUET, normalized_rows, quote_parquet_query, sql_literal,
    )
except ImportError:
    from _common import (
        DASHBOARD_DUCKDB, HISTORY_DB, MONTHLY_DUCKDB, PARQUET, QUARTERS, RESULTS,
        SOURCE_CSV, ZSTD_PARQUET, normalized_rows, quote_parquet_query, sql_literal,
    )


def _query_facts(connection: duckdb.DuckDBPyConnection, path: Path) -> dict[str, object]:
    source = f"read_parquet({sql_literal(path)})"
    row_count, total, min_date, max_date, distinct_dates = connection.execute(
        f"SELECT COUNT(*), ROUND(SUM(part_price), 2), MIN(done_on), MAX(done_on), "
        f"COUNT(DISTINCT done_on) FROM {source}"
    ).fetchone()
    return {
        "rows": row_count,
        "sum_part_price": float(total),
        "min_done_on": str(min_date),
        "max_done_on": str(max_date),
        "distinct_dates": distinct_dates,
    }


def _compression_timings(
    connection: duckdb.DuckDBPyConnection, snappy_sql: str, zstd_sql: str, runs: int = 5
) -> dict[str, dict[str, object]]:
    queries = {"snappy": snappy_sql, "zstd": zstd_sql}
    for sql in queries.values():
        connection.execute(sql).fetchall()
    samples: dict[str, list[float]] = {name: [] for name in queries}
    for iteration in range(runs):
        order = ("snappy", "zstd") if iteration % 2 == 0 else ("zstd", "snappy")
        for name in order:
            started = time.perf_counter_ns()
            connection.execute(queries[name]).fetchall()
            samples[name].append((time.perf_counter_ns() - started) / 1_000_000)
    return {
        name: {
            "median_ms": round(statistics.median(values), 3),
            "min_ms": round(min(values), 3),
            "max_ms": round(max(values), 3),
            "samples_ms": [round(value, 3) for value in values],
        }
        for name, values in samples.items()
    }


def _multiset_fingerprint(cursor: object, batch_size: int = 20_000) -> dict[str, object]:
    """Hash every logical row order-independently without retaining 2M rows."""
    total = 0
    xor = 0
    count = 0
    while batch := cursor.fetchmany(batch_size):  # type: ignore[attr-defined]
        for row in batch:
            canonical = []
            for value in row:
                if hasattr(value, "isoformat") and not isinstance(value, str):
                    canonical.append(value.isoformat())
                elif isinstance(value, float):
                    canonical.append(format(value, ".17g"))
                else:
                    canonical.append(str(value))
            row_hash = int.from_bytes(
                hashlib.sha256(json.dumps(canonical, separators=(",", ":")).encode("utf-8")).digest(),
                "big",
            )
            total = (total + row_hash) % (1 << 256)
            xor ^= row_hash
            count += 1
    return {"rows": count, "sha256_sum_mod_2_256": f"{total:064x}", "sha256_xor": f"{xor:064x}"}


def convert(csv_path: Path = SOURCE_CSV, history_db: Path = HISTORY_DB,
            output_dir: Path | None = None,
            results_dir: Path | None = None) -> dict[str, object]:
    """Read 200k source CSV, create 2M-row Parquet, validate against SQLite."""
    csv_path = csv_path.resolve()
    history_db = history_db.resolve()
    if not csv_path.is_file():
        raise FileNotFoundError(f"Source CSV is missing: {csv_path}; run prepare.py first")
    if not history_db.is_file():
        raise FileNotFoundError(f"Historical SQLite DB is missing: {history_db}; run prepare.py first")
    out = (output_dir or PARQUET.parent).resolve()
    out.mkdir(parents=True, exist_ok=True)
    parquet_path = out / PARQUET.name
    zstd_path = out / ZSTD_PARQUET.name
    tmp_path = out / ".report_history.build.parquet"
    zstd_tmp = out / ".report_zstd.build.parquet"
    for temp in (tmp_path, zstd_tmp):
        if temp.exists():
            temp.unlink()

    con = duckdb.connect()
    try:
        csv_source = f"read_csv_auto({sql_literal(csv_path)}, header=true)"
        con.execute(
            f"COPY (SELECT r.job_id + q.k * 1000000 AS job_id, r.machine_id, r.site, "
            f"r.technician, r.part_no, r.part_price, "
            f"CAST(r.done_on AS DATE) + CAST(q.k * 91 AS INTEGER) AS done_on "
            f"FROM {csv_source} AS r CROSS JOIN range(0, {QUARTERS}) AS q(k)) "
            f"TO {sql_literal(tmp_path)} (FORMAT parquet, COMPRESSION snappy)"
        )
        con.execute(
            f"COPY (SELECT * FROM read_parquet({sql_literal(tmp_path)})) "
            f"TO {sql_literal(zstd_tmp)} (FORMAT parquet, COMPRESSION zstd)"
        )
        parquet_facts = _query_facts(con, tmp_path)
        zstd_facts = _query_facts(con, zstd_tmp)
        if parquet_facts != zstd_facts:
            raise AssertionError("Snappy and zstd Parquet contents differ")

        import sqlite3
        uri = "file:" + str(history_db).replace("\\", "/") + "?mode=ro"
        sqlite = sqlite3.connect(uri, uri=True)
        sqlite_facts = sqlite.execute(
            "SELECT COUNT(*), ROUND(SUM(part_price), 2), MIN(done_on), MAX(done_on), "
            "COUNT(DISTINCT done_on) FROM report_history"
        ).fetchone()
        expected = {
            "rows": sqlite_facts[0],
            "sum_part_price": float(sqlite_facts[1]),
            "min_done_on": sqlite_facts[2],
            "max_done_on": sqlite_facts[3],
            "distinct_dates": sqlite_facts[4],
        }
        if expected != parquet_facts:
            raise AssertionError(f"SQLite/Parquet aggregate mismatch: {expected} != {parquet_facts}")

        sqlite_fingerprint = _multiset_fingerprint(sqlite.execute(
            "SELECT job_id,machine_id,site,technician,part_no,part_price,done_on FROM report_history"
        ))
        parquet_fingerprint = _multiset_fingerprint(con.execute(
            f"SELECT job_id,machine_id,site,technician,part_no,part_price,done_on "
            f"FROM read_parquet({sql_literal(tmp_path)})"
        ))
        if sqlite_fingerprint != parquet_fingerprint:
            raise AssertionError("Historical SQLite and Parquet row-level fingerprints differ")

        dashboard_sql = quote_parquet_query(DASHBOARD_DUCKDB, tmp_path)
        monthly_sql = quote_parquet_query(MONTHLY_DUCKDB, tmp_path)
        duck_dashboard = sorted(normalized_rows(con.execute(dashboard_sql).fetchall()))
        duck_monthly = normalized_rows(con.execute(monthly_sql).fetchall())
        sqlite_dashboard = sorted(normalized_rows(sqlite.execute(
            "SELECT machine_id, site, technician, SUM(part_price) FROM report_history "
            "WHERE done_on >= '2026-01-01' GROUP BY machine_id,site,technician "
        ).fetchall()))
        sqlite_monthly = normalized_rows(sqlite.execute(
            "SELECT strftime('%Y-%m',done_on),machine_id,COUNT(*),SUM(part_price) "
            "FROM report_history GROUP BY 1,2 ORDER BY 1,2"
        ).fetchall())
        if duck_dashboard != sqlite_dashboard:
            raise AssertionError("Dashboard aggregates differ between SQLite and Parquet")
        if duck_monthly != sqlite_monthly:
            raise AssertionError("Monthly aggregates differ between SQLite and Parquet")

        con.execute(
            f"SELECT COUNT(*) FROM read_csv_auto({sql_literal(csv_path)}, header=true)"
        )
        source_csv_rows = con.fetchone()[0]
        if source_csv_rows * QUARTERS != parquet_facts["rows"]:
            raise AssertionError("CSV source count did not expand exactly tenfold")

        snappy_query = quote_parquet_query(DASHBOARD_DUCKDB, tmp_path)
        zstd_query = quote_parquet_query(DASHBOARD_DUCKDB, zstd_tmp)
        compression_timings = _compression_timings(con, snappy_query, zstd_query)
        sqlite.close()

        # Replace prior generated files only after all validations and comparisons pass.
        tmp_path.replace(parquet_path)
        zstd_tmp.replace(zstd_path)
        report = {
            "csv_rows": source_csv_rows,
            "historical_rows": parquet_facts["rows"],
            "sqlite_aggregate": expected,
            "parquet_aggregate": parquet_facts,
            "row_multiset_fingerprint": sqlite_fingerprint,
            "dashboard_groups": len(duck_dashboard),
            "monthly_groups": len(duck_monthly),
            "snappy_parquet_bytes": parquet_path.stat().st_size,
            "zstd_parquet_bytes": zstd_path.stat().st_size,
            "sqlite_history_db_bytes": history_db.stat().st_size,
            "zstd_size_reduction_percent": round(
                (1 - zstd_path.stat().st_size / parquet_path.stat().st_size) * 100, 2
            ),
            "dashboard_query_timings_snappy": compression_timings["snappy"],
            "dashboard_query_timings_zstd": compression_timings["zstd"],
            "compression_query_runs_each": 5,
            "data_equivalence": "PASS",
        }
        result_path = (results_dir or (out / "benchmark-results")).resolve()
        result_path.mkdir(parents=True, exist_ok=True)
        (result_path / "parquet-validation.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8"
        )
        return report
    except Exception:
        for temp in (tmp_path, zstd_tmp):
            if temp.exists():
                temp.unlink()
        raise
    finally:
        con.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=SOURCE_CSV)
    parser.add_argument("--history-db", type=Path, default=HISTORY_DB)
    args = parser.parse_args()
    report = convert(args.csv, args.history_db)
    for key, value in report.items():
        print(f"{key}: {value}")
    print("SQLite/Parquet row, aggregate, dashboard, and monthly equivalence: PASS")


if __name__ == "__main__":
    main()
