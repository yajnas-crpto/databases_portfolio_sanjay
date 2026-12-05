"""Compare isolated SQLite index states without modifying warehouse.db.

This is an improved future benchmark design. It was not executed as part of the
portfolio documentation update. Each variant starts from a fresh SQLite backup
of the source database and receives only its named secondary index.
"""
import argparse
import json
import platform
import sqlite3
import statistics
import sys
import tempfile
import time
from pathlib import Path

DB = Path(__file__).with_name("warehouse.db")
INDEXES = {
    "ix_orders_ordered_on": "CREATE INDEX ix_orders_ordered_on ON orders(ordered_on)",
    "ix_orderline_order": "CREATE INDEX ix_orderline_order ON order_line(order_id)",
    "ix_orderline_product": "CREATE INDEX ix_orderline_product ON order_line(product_id)",
}
QUERIES = {
    "dashboard": """
        SELECT c.city, COUNT(DISTINCT c.customer_id) AS customers,
               SUM(ol.qty * p.price) AS revenue
        FROM customer c
        JOIN orders o ON o.customer_id = c.customer_id
        JOIN order_line ol ON ol.order_id = o.order_id
        JOIN product p ON p.product_id = ol.product_id
        WHERE o.ordered_on >= '2025-01-01' AND o.ordered_on < '2026-01-01'
        GROUP BY c.city
        ORDER BY revenue DESC
    """,
    "single_day": """
        SELECT o.order_id, o.ordered_on, c.name
        FROM orders o JOIN customer c ON c.customer_id = o.customer_id
        WHERE o.ordered_on = '2026-02-14'
    """,
    # Control query: direct product lookup uses product's PK; it does not
    # reference order_line and is not evidence about ix_orderline_product.
    "product_lookup": "SELECT product_id, price FROM product WHERE product_id = 1",
}


def make_variant(source: sqlite3.Connection, path: Path, index_name: str | None) -> sqlite3.Connection:
    target = sqlite3.connect(path)
    try:
        source.backup(target)
        explicit_indexes = [
            row[0] for row in target.execute(
                "SELECT name FROM sqlite_master WHERE type='index' AND sql IS NOT NULL"
            )
        ]
        for name in explicit_indexes:
            quoted_name = name.replace('"', '""')
            target.execute(f'DROP INDEX IF EXISTS "{quoted_name}"')
        if index_name is not None:
            target.execute(INDEXES[index_name])
        target.commit()
        return target
    except Exception:
        target.close()
        raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=7)
    parser.add_argument("--output", type=Path, help="Optional path for JSON evidence")
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be at least 1")
    if not DB.is_file():
        raise SystemExit(f"Source database not found: {DB}")

    source = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
    report = {
        "source": str(DB),
        "runs": args.runs,
        "environment": {
            "python": platform.python_version(),
            "sqlite": sqlite3.sqlite_version,
            "platform": platform.platform(),
            "executable": sys.executable,
        },
        "variants": {},
    }
    expected_results = {}
    variants = [("baseline", None), *((name, name) for name in INDEXES)]
    try:
        with tempfile.TemporaryDirectory(prefix="module03-index-bench-") as temp_dir:
            for variant, index_name in variants:
                db_path = Path(temp_dir) / f"{variant}.db"
                conn = make_variant(source, db_path, index_name)
                try:
                    entry = {"index": index_name, "queries": {}}
                    for query_name, sql in QUERIES.items():
                        plan = [row[3] for row in conn.execute("EXPLAIN QUERY PLAN " + sql)]
                        samples_ms = []
                        result = None
                        for _ in range(args.runs):
                            start = time.perf_counter()
                            rows = conn.execute(sql).fetchall()
                            samples_ms.append((time.perf_counter() - start) * 1000)
                            if result is None:
                                result = rows
                            elif rows != result:
                                raise RuntimeError(f"Result mismatch in {variant}/{query_name}")
                        if query_name in expected_results and result != expected_results[query_name]:
                            raise RuntimeError(f"Cross-state result mismatch for {query_name} in {variant}")
                        expected_results.setdefault(query_name, result)
                        entry["queries"][query_name] = {
                            "plan": plan,
                            "samples_ms": samples_ms,
                            "median_ms": statistics.median(samples_ms),
                            "result_rows": len(result or []),
                        }
                    report["variants"][variant] = entry
                finally:
                    conn.close()
    finally:
        source.close()
    serialized = json.dumps(report, indent=2, default=list)
    if args.output:
        args.output.write_text(serialized + "\n", encoding="utf-8")
    else:
        print(serialized)


if __name__ == "__main__":
    main()
