# Module 6a benchmark evidence

These files are generated locally by the Module 6a scripts; they are evidence from this machine and are not universal performance claims.

- `prepare-validation.json` — source and historical SQLite row counts, date bounds, sums, and file sizes.
- `parquet-validation.json` — original CSV count, Parquet/SQLite analytical equivalence, Parquet sizes, zstd reduction, and compression-query medians.
- `sqlite-vs-duckdb.csv` / `.json` — actual dashboard and month-by-machine query samples, medians, ranges, speedups, result row counts, and runtime environment.
- `explain-analyze.txt` / `.json` — actual DuckDB plans for the exact two analytical workloads benchmarked in `race.py`.
- `boundary-results.csv` / `.json` — insert, repeated insert, point lookup, and selective-query workload samples.

To regenerate from the repository root, run `prepare.py`, `to_parquet.py`, `race.py`, `explain.py`, and `boundary.py` in that order. `prepare.py` never writes to `Module05/normalize.db`. Dataset files are ignored by Git; benchmark evidence is retained for review.
