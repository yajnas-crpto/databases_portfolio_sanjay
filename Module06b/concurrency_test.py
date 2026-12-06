"""Module 6b, Task 1 (The Boundary): two writers on one embedded SQLite file.

Runs four small experiments against a temporary database and writes the
observations to Module06b/results/concurrency-results.json:

1. Rollback-journal mode, second writer with no busy timeout -> "database is locked".
2. Rollback-journal mode, second writer with a busy timeout -> waits, then succeeds
   after the first writer commits.
3. WAL mode: a reader keeps reading the last committed snapshot while a writer
   holds an open write transaction; a second writer is still refused.
4. Final integrity: every committed row from both writers is present.

Only the standard library is used. Nothing outside a temporary directory is
written except the results JSON.

Usage (from the repository root):
    .venv\\Scripts\\python.exe Module06b\\concurrency_test.py
"""

from __future__ import annotations

import json
import platform
import sqlite3
import tempfile
import threading
import time
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results" / "concurrency-results.json"


def connect(path: Path, timeout: float, shared: bool = False) -> sqlite3.Connection:
    # isolation_level=None -> we issue BEGIN/COMMIT ourselves.
    # shared=True lets a helper thread commit this connection's transaction.
    return sqlite3.connect(
        path, timeout=timeout, isolation_level=None, check_same_thread=not shared
    )


def setup(path: Path, journal_mode: str) -> None:
    con = connect(path, 5)
    mode = con.execute(f"PRAGMA journal_mode={journal_mode}").fetchone()[0]
    assert mode.lower() == journal_mode.lower(), mode
    con.execute(
        "CREATE TABLE IF NOT EXISTS reading("
        " id INTEGER PRIMARY KEY, writer TEXT NOT NULL, value REAL NOT NULL) STRICT"
    )
    con.close()


def exp1_no_timeout(path: Path) -> dict:
    setup(path, "delete")
    a = connect(path, 5)
    b = connect(path, 0)  # no waiting at all
    a.execute("BEGIN IMMEDIATE")
    a.execute("INSERT INTO reading(writer, value) VALUES ('A', 1.0)")
    error = None
    try:
        b.execute("BEGIN IMMEDIATE")
        b.execute("INSERT INTO reading(writer, value) VALUES ('B', 2.0)")
        b.execute("COMMIT")
    except sqlite3.OperationalError as exc:
        error = str(exc)
    a.execute("COMMIT")
    a.close()
    b.close()
    return {
        "journal_mode": "delete",
        "second_writer_timeout_s": 0,
        "second_writer_error": error,
    }


def exp2_busy_timeout(path: Path, hold_s: float = 0.5) -> dict:
    setup(path, "delete")
    a = connect(path, 5, shared=True)
    a.execute("BEGIN IMMEDIATE")
    a.execute("INSERT INTO reading(writer, value) VALUES ('A', 3.0)")

    def release() -> None:
        time.sleep(hold_s)
        a.execute("COMMIT")

    t = threading.Thread(target=release)
    b = connect(path, 5)  # waits up to 5 s for the lock
    t.start()
    start = time.perf_counter()
    error = None
    try:
        b.execute("BEGIN IMMEDIATE")
        b.execute("INSERT INTO reading(writer, value) VALUES ('B', 4.0)")
        b.execute("COMMIT")
    except sqlite3.OperationalError as exc:
        error = str(exc)
    waited_ms = (time.perf_counter() - start) * 1000
    t.join()
    a.close()
    b.close()
    return {
        "journal_mode": "delete",
        "first_writer_holds_lock_s": hold_s,
        "second_writer_timeout_s": 5,
        "second_writer_error": error,
        "second_writer_waited_ms": round(waited_ms, 1),
    }


def exp3_wal_reader(path: Path) -> dict:
    setup(path, "wal")
    a = connect(path, 5)
    reader = connect(path, 0)
    b = connect(path, 0)
    before = reader.execute("SELECT COUNT(*) FROM reading").fetchone()[0]

    a.execute("BEGIN IMMEDIATE")
    a.execute("INSERT INTO reading(writer, value) VALUES ('A', 5.0)")

    reader_error = None
    during = None
    try:
        during = reader.execute("SELECT COUNT(*) FROM reading").fetchone()[0]
    except sqlite3.OperationalError as exc:
        reader_error = str(exc)

    writer_error = None
    try:
        b.execute("BEGIN IMMEDIATE")
        b.execute("COMMIT")
    except sqlite3.OperationalError as exc:
        writer_error = str(exc)

    a.execute("COMMIT")
    after = reader.execute("SELECT COUNT(*) FROM reading").fetchone()[0]
    for c in (a, reader, b):
        c.close()
    return {
        "journal_mode": "wal",
        "rows_before_write": before,
        "rows_seen_by_reader_during_open_write": during,
        "reader_error": reader_error,
        "second_writer_error": writer_error,
        "rows_after_commit": after,
    }


def exp4_integrity(path: Path) -> dict:
    con = connect(path, 5)
    rows = con.execute(
        "SELECT writer, COUNT(*) FROM reading GROUP BY writer ORDER BY writer"
    ).fetchall()
    check = con.execute("PRAGMA integrity_check").fetchone()[0]
    con.close()
    return {"rows_per_writer": dict(rows), "integrity_check": check}


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "concurrency.db"
        result = {
            "environment": {
                "python": platform.python_version(),
                "sqlite": sqlite3.sqlite_version,
                "platform": platform.platform(),
            },
            "exp1_locked_without_timeout": exp1_no_timeout(db),
            "exp2_waits_with_busy_timeout": exp2_busy_timeout(db),
            "exp3_wal_reader_vs_writer": exp3_wal_reader(db),
        }
        result["exp4_final_integrity"] = exp4_integrity(db)

    RESULTS.parent.mkdir(exist_ok=True)
    RESULTS.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
