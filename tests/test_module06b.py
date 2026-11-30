"""Integration checks for Module 6b JSON and key-value experiments."""

from __future__ import annotations

import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from Module06b.json_bench import run_json_experiment
from Module06b.kv_compare import run_comparison


class Module06bIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="module06b-test-")
        self.out = Path(self.temporary.name)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_json_validity_extraction_index_and_plans(self) -> None:
        db = self.out / "polyglot.db"
        result = run_json_experiment(db, self.out)
        self.assertEqual(result["rows"], 3)
        self.assertEqual(result["indexed_vendor_result"], result["arrow_vendor_result"])
        self.assertIn("json_valid", result["invalid_json_rejection"].lower())
        connection = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
        try:
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM device").fetchone()[0], 3)
            self.assertEqual(connection.execute(
                "SELECT json_extract(meta,'$.vendor') FROM device WHERE name='cnc-02'"
            ).fetchone()[0], "Fanuc")
            indexes = connection.execute(
                "SELECT name FROM sqlite_master WHERE type='index' AND name='ix_device_vendor'"
            ).fetchall()
            self.assertEqual(indexes, [("ix_device_vendor",)])
        finally:
            connection.close()
        plans = (self.out / "json-query-plans.txt").read_text(encoding="utf-8")
        self.assertIn("json_extract_expression", plans)
        self.assertIn("arrow_shorthand_same_path", plans)

    def test_key_value_data_integrity_timings_and_outputs(self) -> None:
        result = run_comparison(count=1_000, runs=3, output_dir=self.out)
        primary = result["primary_measurements"]
        self.assertEqual(set(primary), {
            "shelve_write_set_s", "shelve_read_get_s", "sqlite_write_set_s", "sqlite_read_get_s"
        })
        for stats in primary.values():
            self.assertGreaterEqual(stats["median_s"], 0)
            self.assertEqual(len(stats["samples_s"]), 3)
        self.assertEqual(result["value_equivalence"], "PASS for every key in every run")
        self.assertTrue(result["environment"]["dbm_backend_observed"])
        self.assertIn("shelve_total_s", result["statistics"])
        self.assertIn("sqlite_total_s", result["statistics"])
        self.assertEqual(len(result["sqlite_cross_session_query"]), 4)
        self.assertTrue((self.out / "kv-results.csv").is_file())
        parsed = json.loads((self.out / "kv-results.json").read_text(encoding="utf-8"))
        self.assertIn("storage_median_bytes", parsed)


if __name__ == "__main__":
    unittest.main()
