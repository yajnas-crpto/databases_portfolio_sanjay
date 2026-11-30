"""Build ten 91-day copies from the original Module 5 report table.

Run from any working directory with the repository's Python environment:
    .venv/Scripts/python.exe Module06a/prepare.py

The Module 5 database is opened read-only and is never modified. Output files
are built beside their final names and replaced only after validation succeeds.
"""

from __future__ import annotations

import argparse
import csv
import json
import sqlite3
from datetime import date, timedelta
from pathlib import Path

try:  # import works both as a package and as a directly executed script
    from ._common import (
        DAYS_PER_QUARTER, EXPECTED_SOURCE_ROWS, HISTORY_DB, QUARTERS, RESULTS, SOURCE_CSV, SOURCE_DB,
    )
except ImportError:
    from _common import (
        DAYS_PER_QUARTER, EXPECTED_SOURCE_ROWS, HISTORY_DB, QUARTERS, RESULTS, SOURCE_CSV, SOURCE_DB,
    )

EXPECTED_COLUMNS = (
    "job_id", "machine_id", "site", "technician", "part_no", "part_price", "done_on"
)


def _unlink_owned_temp(path: Path) -> None:
    if path.exists():
        path.unlink()


def prepare(source_db: Path = SOURCE_DB, output_dir: Path | None = None,
            results_dir: Path | None = None) -> dict[str, object]:
    """Create historical SQLite and original-size CSV; return verified facts."""
    source_db = source_db.resolve()
    if not source_db.is_file():
        raise FileNotFoundError(f"Module 5 source database not found: {source_db}")
    out = (output_dir or HISTORY_DB.parent).resolve()
    out.mkdir(parents=True, exist_ok=True)
    db_path = out / "history.db"
    csv_path = out / "report_jobpart.csv"
    db_tmp = out / ".history.build.db"
    csv_tmp = out / ".report_jobpart.build.csv"
    _unlink_owned_temp(db_tmp)
    _unlink_owned_temp(csv_tmp)

    source_uri = "file:" + str(source_db).replace("\\", "/") + "?mode=ro"
    source = sqlite3.connect(source_uri, uri=True)
    target: sqlite3.Connection | None = None
    try:
        tables = source.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='report_jobpart'"
        ).fetchone()
        if not tables:
            raise ValueError(f"{source_db} has no report_jobpart table")
        columns = tuple(row[1] for row in source.execute("PRAGMA table_info(report_jobpart)"))
        if columns != EXPECTED_COLUMNS:
            raise ValueError(f"Unexpected report_jobpart columns: {columns!r}")
        source_count, source_sum, source_min, source_max = source.execute(
            "SELECT COUNT(*), ROUND(SUM(part_price), 2), MIN(done_on), MAX(done_on) "
            "FROM report_jobpart"
        ).fetchone()
        if source_count != EXPECTED_SOURCE_ROWS:
            raise ValueError(
                f"Expected {EXPECTED_SOURCE_ROWS:,} source rows; found {source_count:,}"
            )
        if source_min is None or source_max is None:
            raise ValueError("Source report_jobpart has no dated rows")

        target = sqlite3.connect(db_tmp)
        target.execute("PRAGMA journal_mode = DELETE")
        target.execute(
            "CREATE TABLE report_history (job_id INTEGER NOT NULL, machine_id TEXT NOT NULL, "
            "site TEXT NOT NULL, technician TEXT NOT NULL, part_no TEXT NOT NULL, "
            "part_price REAL NOT NULL, done_on TEXT NOT NULL)"
        )
        target.execute(
            "CREATE TEMP TABLE source_report (job_id INTEGER, machine_id TEXT, site TEXT, "
            "technician TEXT, part_no TEXT, part_price REAL, done_on TEXT)"
        )

        with csv_tmp.open("w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(EXPECTED_COLUMNS)
            cursor = source.execute("SELECT * FROM report_jobpart ORDER BY job_id, part_no")
            while batch := cursor.fetchmany(10_000):
                writer.writerows(batch)
                target.executemany(
                    "INSERT INTO source_report VALUES (?, ?, ?, ?, ?, ?, ?)", batch
                )
        with csv_tmp.open(newline="", encoding="utf-8") as csv_file:
            reader = csv.reader(csv_file)
            header = next(reader, None)
            csv_rows = sum(1 for _ in reader)
        if header != list(EXPECTED_COLUMNS) or csv_rows != source_count:
            raise AssertionError(
                f"CSV validation failed: header={header!r}, rows={csv_rows}, expected={source_count}"
            )

        target.execute(
            "WITH RECURSIVE quarter(k) AS (SELECT 0 UNION ALL SELECT k + 1 FROM quarter "
            "WHERE k < ?) "
            "INSERT INTO report_history "
            "SELECT r.job_id + quarter.k * 1000000, r.machine_id, r.site, r.technician, "
            "r.part_no, r.part_price, date(r.done_on, '+' || "
            "(quarter.k * ?) || ' days') "
            "FROM source_report AS r CROSS JOIN quarter",
            (QUARTERS - 1, DAYS_PER_QUARTER),
        )
        target.execute("DROP TABLE temp.source_report")
        target.commit()

        history_count, history_sum, history_min, history_max, date_count = target.execute(
            "SELECT COUNT(*), ROUND(SUM(part_price), 2), MIN(done_on), MAX(done_on), "
            "COUNT(DISTINCT done_on) FROM report_history"
        ).fetchone()
        expected_max = (date.fromisoformat(source_max) + timedelta(
            days=(QUARTERS - 1) * DAYS_PER_QUARTER
        )).isoformat()
        if history_count != source_count * QUARTERS:
            raise AssertionError(f"Historical row count {history_count} is not 10x source")
        if round(history_sum, 2) != round(source_sum * QUARTERS, 2):
            raise AssertionError(f"Historical price sum {history_sum} does not match source x 10")
        if history_min != source_min or history_max != expected_max:
            raise AssertionError(
                f"Unexpected date range {history_min}..{history_max}; "
                f"expected {source_min}..{expected_max}"
            )
        if date_count != 90 * QUARTERS:
            raise AssertionError(f"Expected 900 distinct historical dates, found {date_count}")
        integrity = target.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            raise AssertionError(f"Historical database integrity check failed: {integrity}")

        target.execute("PRAGMA optimize")
        target.close()
        target = None
        source.close()
        source = None  # type: ignore[assignment]
        # Both outputs have been fully written and checked before replacing prior results.
        csv_tmp.replace(csv_path)
        db_tmp.replace(db_path)

        report = {
            "source_database": str(source_db),
            "source_rows": source_count,
            "source_sum_part_price": source_sum,
            "history_rows": history_count,
            "history_sum_part_price": history_sum,
            "history_min_done_on": history_min,
            "history_max_done_on": history_max,
            "history_distinct_dates": date_count,
            "history_integrity_check": integrity,
            "quarters": QUARTERS,
            "days_per_quarter": DAYS_PER_QUARTER,
            "csv_rows_excluding_header": csv_rows,
            "csv_bytes": csv_path.stat().st_size,
            "history_database_bytes": db_path.stat().st_size,
        }
        result_path = (results_dir or (out / "benchmark-results")).resolve()
        result_path.mkdir(parents=True, exist_ok=True)
        (result_path / "prepare-validation.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8"
        )
        return report
    except Exception:
        if target is not None:
            target.close()
        if source is not None:
            source.close()
        _unlink_owned_temp(db_tmp)
        _unlink_owned_temp(csv_tmp)
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE_DB, help="Module 5 source DB")
    args = parser.parse_args()
    facts = prepare(args.source)
    for key, value in facts.items():
        print(f"{key}: {value}")
    print("Module 5 source was opened read-only; historical build validation: PASS")


if __name__ == "__main__":
    main()
