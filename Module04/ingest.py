"""Idempotently ingest the Module 4 CSV into a SQLite database."""

import argparse
import csv
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_DB = HERE / "edge.db"
DEFAULT_CSV = HERE / "readings.csv"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db-path", type=Path, default=DEFAULT_DB,
                        help="target database (default: Module04/edge.db)")
    parser.add_argument("--csv-path", type=Path, default=DEFAULT_CSV,
                        help="input CSV (default: Module04/readings.csv)")
    args = parser.parse_args()

    incoming_data = []
    with args.csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        for row in reader:
            if not row or row[0] == "sensor_id":
                continue
            incoming_data.append((int(row[0]), row[1], float(row[2]), int(row[3])))

    conn = sqlite3.connect(args.db_path)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executemany(
            """INSERT INTO reading(sensor_id, ts, value, interval_s)
               VALUES (?, ?, ?, ?)
               ON CONFLICT(sensor_id, ts) DO UPDATE SET
                 value = excluded.value""",
            incoming_data,
        )
        conn.commit()
        count = conn.execute(
            "SELECT COUNT(*) FROM reading WHERE sensor_id = 1"
        ).fetchone()[0]
        print(f"Total readings for sensor 1: {count}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
