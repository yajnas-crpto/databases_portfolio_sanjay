"""Integration checks for the Module 6a reproducible pipeline."""

from __future__ import annotations

import csv
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from Module06a.boundary import run_boundary
from Module06a.explain import explain
from Module06a.prepare import prepare
from Module06a.race import run_race
from Module06a.to_parquet import convert


class Module06aIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temporary = tempfile.TemporaryDirectory(prefix="module06a-test-")
        cls.out = Path(cls.temporary.name)
        cls.source = ROOT / "Module05" / "normalize.db"
        if not cls.source.is_file():
            raise unittest.SkipTest("Module05/normalize.db is required for the Module 6a integration test")
        cls.prepared = prepare(cls.source, cls.out)
        cls.parquet_report = convert(
            cls.out / "report_jobpart.csv", cls.out / "history.db", cls.out
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temporary.cleanup()

    def test_historical_rows_dates_and_aggregates(self) -> None:
        self.assertEqual(self.prepared["source_rows"], 200_000)
        self.assertEqual(self.prepared["history_rows"], 2_000_000)
        self.assertEqual(self.prepared["history_sum_part_price"], 21_000_000.0)
        self.assertEqual(self.prepared["history_distinct_dates"], 900)
        connection = sqlite3.connect(self.out / "history.db")
        try:
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM report_history").fetchone()[0], 2_000_000)
        finally:
            connection.close()

    def test_csv_has_original_rows_and_parquet_is_equivalent(self) -> None:
        with (self.out / "report_jobpart.csv").open(newline="", encoding="utf-8") as file:
            self.assertEqual(sum(1 for _ in csv.reader(file)), 200_001)
        self.assertEqual(self.parquet_report["historical_rows"], 2_000_000)
        self.assertEqual(self.parquet_report["data_equivalence"], "PASS")
        self.assertEqual(self.parquet_report["dashboard_groups"], 350)
        self.assertEqual(self.parquet_report["row_multiset_fingerprint"]["rows"], 2_000_000)
        self.assertEqual(self.parquet_report["monthly_groups"], 1_500)
        with duckdb.connect() as connection:
            self.assertEqual(connection.execute(
                f"SELECT COUNT(*) FROM read_parquet('{(self.out / 'report_history.parquet').as_posix()}')"
            ).fetchone()[0], 2_000_000)
            parquet_sum = connection.execute(
                f"SELECT ROUND(SUM(part_price),2) FROM read_parquet('{(self.out / 'report_history.parquet').as_posix()}')"
            ).fetchone()[0]
        self.assertEqual(float(parquet_sum), 21_000_000.0)

    def test_race_checks_equivalence_and_saves_environment_results(self) -> None:
        result = run_race(self.out / "history.db", self.out / "report_history.parquet", self.out, runs=5)
        self.assertTrue(result["queries"]["dashboard"]["equivalent"])
        self.assertTrue(result["queries"]["monthly"]["equivalent"])
        self.assertEqual(result["queries"]["dashboard"]["result_rows"], 350)
        self.assertTrue((self.out / "sqlite-vs-duckdb.csv").is_file())
        self.assertTrue((self.out / "sqlite-vs-duckdb.json").is_file())
        parsed = json.loads((self.out / "sqlite-vs-duckdb.json").read_text(encoding="utf-8"))
        self.assertIn("environment", parsed)
        csv_header = (self.out / "sqlite-vs-duckdb.csv").read_text(encoding="utf-8").splitlines()[0]
        self.assertIn("platform", csv_header)

    def test_explain_analyze_uses_analytical_queries_and_saves_plans(self) -> None:
        result = explain(self.out / "report_history.parquet", self.out)
        self.assertEqual(set(result["plans"]), {"dashboard", "monthly"})
        text = (self.out / "explain-analyze.txt").read_text(encoding="utf-8")
        self.assertIn("EXPLAIN ANALYZE", text)
        self.assertIn("READ_PARQUET", text.upper())

    def test_transactional_boundary_workloads_execute_and_validate(self) -> None:
        report = run_boundary(runs=5, row_count=1_000, output_dir=self.out)
        self.assertEqual(report["rows"], 1_000)
        for workload in ("single_row_inserts", "repeated_inserts", "point_lookups", "small_selective_query"):
            self.assertEqual(len(report["results"][workload]["sqlite"]["samples_ms"]), 5)
            self.assertEqual(len(report["results"][workload]["duckdb"]["samples_ms"]), 5)
        self.assertTrue((self.out / "boundary-results.csv").is_file())


if __name__ == "__main__":
    unittest.main()
