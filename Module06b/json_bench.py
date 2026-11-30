"""Build and verify the SQLite JSON metadata experiment from Module 6b."""

from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB_PATH = HERE / "polyglot.db"
RESULTS = HERE / "results"

DEVICES = (
    ("cnc-01", {"vendor": "Siemens", "firmware": "4.2", "calibrated": "2026-01-10"}),
    ("cnc-02", {"vendor": "Fanuc", "firmware": "3.9"}),
    ("molder-07", {"vendor": "Arburg", "firmware": "8.1", "calibrated": "2025-11-02", "nozzle_mm": 2.5}),
)


def run_json_experiment(db_path: Path = DB_PATH, results_dir: Path = RESULTS) -> dict[str, object]:
    db_path = db_path.resolve()
    results_dir.mkdir(parents=True, exist_ok=True)
    temp_db = db_path.with_name("." + db_path.stem + ".build.db")
    for candidate in (temp_db, Path(str(temp_db) + "-journal")):
        if candidate.exists():
            candidate.unlink()
    strict_supported = sqlite3.sqlite_version_info >= (3, 37, 0)
    con = sqlite3.connect(temp_db)
    plans: dict[str, list[tuple]] = {}
    try:
        con.execute("PRAGMA journal_mode=DELETE")
        strict = " STRICT" if strict_supported else ""
        con.execute(
            "CREATE TABLE device(device_id INTEGER PRIMARY KEY, name TEXT NOT NULL, "
            "meta TEXT NOT NULL CHECK(json_valid(meta)))" + strict
        )
        con.executemany(
            "INSERT INTO device(name,meta) VALUES (?,?)",
            [(name, json.dumps(meta, separators=(",", ":"), sort_keys=True)) for name, meta in DEVICES],
        )
        extracted = con.execute(
            "SELECT name,json_extract(meta,'$.vendor') AS vendor FROM device ORDER BY name"
        ).fetchall()
        shorthand = con.execute(
            "SELECT name,meta ->> '$.firmware' AS firmware FROM device ORDER BY name"
        ).fetchall()
        each_rows = con.execute(
            "SELECT d.name,j.key,j.value FROM device AS d,json_each(d.meta) AS j "
            "WHERE d.name=? ORDER BY j.key", ("cnc-01",)
        ).fetchall()
        if extracted != [("cnc-01", "Siemens"), ("cnc-02", "Fanuc"), ("molder-07", "Arburg")]:
            raise AssertionError(f"Unexpected json_extract result: {extracted!r}")
        if shorthand != [("cnc-01", "4.2"), ("cnc-02", "3.9"), ("molder-07", "8.1")]:
            raise AssertionError(f"Unexpected ->> result: {shorthand!r}")
        if len(each_rows) != 3:
            raise AssertionError(f"Expected three cnc-01 json_each keys, got {each_rows!r}")

        con.execute("CREATE INDEX ix_device_vendor ON device(json_extract(meta,'$.vendor'))")
        exact_sql = "SELECT name FROM device WHERE json_extract(meta,'$.vendor')='Fanuc'"
        arrow_sql = "SELECT name FROM device WHERE meta ->> '$.vendor'='Fanuc'"
        exact_result = con.execute(exact_sql).fetchall()
        arrow_result = con.execute(arrow_sql).fetchall()
        if exact_result != arrow_result or exact_result != [("cnc-02",)]:
            raise AssertionError(f"Indexed and shorthand queries differ: {exact_result}, {arrow_result}")
        plans["json_extract_expression"] = con.execute("EXPLAIN QUERY PLAN " + exact_sql).fetchall()
        plans["arrow_shorthand_same_path"] = con.execute("EXPLAIN QUERY PLAN " + arrow_sql).fetchall()

        invalid_json_error = None
        try:
            con.execute("INSERT INTO device(name,meta) VALUES (?,?)", ("invalid", "{not-json"))
        except sqlite3.IntegrityError as error:
            invalid_json_error = str(error)
        else:
            raise AssertionError("Invalid JSON was accepted despite CHECK(json_valid(meta))")
        con.commit()
        integrity = con.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            raise AssertionError(f"SQLite integrity check failed: {integrity}")
        report: dict[str, object] = {
            "sqlite_version": sqlite3.sqlite_version,
            "strict_table_supported_and_used": strict_supported,
            "rows": con.execute("SELECT COUNT(*) FROM device").fetchone()[0],
            "json_extract": extracted,
            "arrow_firmware": shorthand,
            "json_each_cnc01": each_rows,
            "indexed_vendor_result": exact_result,
            "arrow_vendor_result": arrow_result,
            "query_plans": {key: [list(row) for row in value] for key, value in plans.items()},
            "invalid_json_rejection": invalid_json_error,
            "integrity_check": integrity,
            "plan_interpretation": "Plans are captured from this SQLite build; expression-index use is observed, not assumed.",
        }
        con.close()
        temp_db.replace(db_path)
        (results_dir / "json-experiment.json").write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")
        text = [f"SQLite {sqlite3.sqlite_version}; STRICT used: {strict_supported}"]
        for name, plan in plans.items():
            text.append(f"\n{name}\n" + "\n".join(str(row) for row in plan))
        text.append(f"\ninvalid JSON rejected: {invalid_json_error}")
        (results_dir / "json-query-plans.txt").write_text("\n".join(text) + "\n", encoding="utf-8")
        return report
    except Exception:
        con.close()
        if temp_db.exists():
            temp_db.unlink()
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DB_PATH)
    args = parser.parse_args()
    report = run_json_experiment(args.db)
    print(json.dumps(report, indent=2, default=str))
    print(f"Saved {RESULTS / 'json-query-plans.txt'}")


if __name__ == "__main__":
    main()
