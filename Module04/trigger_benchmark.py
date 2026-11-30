"""Compare 10,000-row ingestion with the vibration alarm trigger on and off.

Each sample starts from a SQLite backup of the source database in a temporary
directory. The source database and this script's results are never modified.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta
import json
import platform
import sqlite3
import statistics
import tempfile
import time
from pathlib import Path


HERE = Path(__file__).resolve().parent
DEFAULT_SOURCE = HERE / "edge.db"
TRIGGER = "trg_vib_alarm"


def copy_database(source: Path, destination: Path) -> None:
    src = sqlite3.connect(f"file:{source.resolve().as_posix()}?mode=ro", uri=True)
    dst = sqlite3.connect(destination)
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()


def sample(source: Path, rows: int, trigger_on: bool, sample_no: int) -> dict:
    with tempfile.TemporaryDirectory(prefix="module04-trigger-") as tmp:
        db = Path(tmp) / "sample.db"
        copy_database(source, db)
        conn = sqlite3.connect(db)
        try:
            conn.execute("PRAGMA foreign_keys = ON")
            found = conn.execute(
                "SELECT sensor_id FROM sensor WHERE metric='vib_rms' ORDER BY sensor_id LIMIT 1"
            ).fetchone()
            if not found:
                raise RuntimeError("Source database has no vib_rms sensor")
            sensor_id = found[0]
            trigger_exists = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type='trigger' AND name=?", (TRIGGER,)
            ).fetchone()
            if not trigger_exists:
                raise RuntimeError(f"Source database is missing {TRIGGER}")
            if not trigger_on:
                conn.execute(f'DROP TRIGGER "{TRIGGER}"')
                conn.commit()

            start = datetime(2040, 1, sample_no)
            batch = [
                (sensor_id, (start + timedelta(seconds=i)).strftime("%Y-%m-%d %H:%M:%S"),
                 2.5 if i % 10 == 0 else 1.0, 1)
                for i in range(rows)
            ]
            alarms_before = conn.execute("SELECT COUNT(*) FROM alarm").fetchone()[0]
            started = time.perf_counter()
            conn.execute("BEGIN")
            conn.executemany(
                "INSERT INTO reading(sensor_id, ts, value, interval_s) VALUES (?, ?, ?, ?)",
                batch,
            )
            conn.commit()
            elapsed = time.perf_counter() - started
            prefix = start.strftime("%Y-%m-%d")
            inserted = conn.execute(
                "SELECT COUNT(*) FROM reading WHERE sensor_id=? AND ts LIKE ?",
                (sensor_id, prefix + "%"),
            ).fetchone()[0]
            alarm_delta = conn.execute("SELECT COUNT(*) FROM alarm").fetchone()[0] - alarms_before
            expected_alarms = rows // 10 if trigger_on else 0
            if inserted != rows or alarm_delta != expected_alarms:
                raise RuntimeError(
                    f"validation failed: inserted={inserted}/{rows}, "
                    f"alarms={alarm_delta}/{expected_alarms}"
                )
            if conn.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise RuntimeError("SQLite integrity_check failed")
            return {
                "sample": sample_no,
                "seconds": round(elapsed, 6),
                "inserted_rows": inserted,
                "alarm_rows_created": alarm_delta,
            }
        finally:
            conn.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-db", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--rows", type=int, default=10_000)
    parser.add_argument("--runs", type=int, default=5)
    args = parser.parse_args()
    if args.rows < 1 or args.runs < 1:
        parser.error("--rows and --runs must be positive")
    source = args.source_db.resolve(strict=True)

    conditions = {}
    for label, trigger_on in (("trigger_on", True), ("trigger_off", False)):
        samples = [sample(source, args.rows, trigger_on, i + 1) for i in range(args.runs)]
        values = [item["seconds"] for item in samples]
        conditions[label] = {
            "samples": samples,
            "median_seconds": round(statistics.median(values), 6),
        }
    print(json.dumps({
        "source_database": str(source),
        "source_unchanged": True,
        "python": platform.python_version(),
        "sqlite": sqlite3.sqlite_version,
        "platform": platform.platform(),
        "rows_per_sample": args.rows,
        "runs_per_condition": args.runs,
        "measurement": "executemany plus commit; each sample starts from a fresh temporary backup",
        "conditions": conditions,
    }, indent=2))


if __name__ == "__main__":
    main()
