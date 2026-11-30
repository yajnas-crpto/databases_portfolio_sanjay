# Module 6a — DuckDB notes

## Data provenance and reproducibility

The source is the existing `Module05/normalize.db` `report_jobpart` table, not a regenerated substitute. `prepare.py` verifies its seven expected columns, 200,000 rows, date range, and sum while opening the source read-only. It writes those original rows to CSV and independently uses ten values `k = 0..9` to build SQLite history with `done_on + 91*k days` and `job_id + 1,000,000*k`. `to_parquet.py` reads the original CSV and applies the same ten shifts once. It does not expand the already-expanded history a second time.

The Module 5 source was present and passed read-only integrity checks. `Module05/setup.sql` contains the deterministic 20,000-job × 10-part dataset and normalized/report-table reconstruction; the Module 5 runner documents rebuilding into the separate `normalize-benchmark.db`. That setup was inspected but not rerun, to preserve existing Module 5 artifacts. No fallback dataset was needed.

The validation JSON files record the actual row counts, date bounds, sums, grouped-result equivalence, sizes, and environment. The two analytical comparisons use identical grouping keys and date conditions. Monthly `job_parts` counts report `report_jobpart` rows, not distinct job IDs.

## Analytical plan observations

See [`benchmark-results/explain-analyze.txt`](./benchmark-results/explain-analyze.txt) for actual DuckDB plans and [`benchmark-results/sqlite-vs-duckdb.csv`](./benchmark-results/sqlite-vs-duckdb.csv) for the local measurements. DuckDB `EXPLAIN ANALYZE` executes the query. In the captured dashboard plan, `READ_PARQUET` scanned 2,000,000 rows and projected `machine_id`, `site`, `technician`, and `part_price`; `HASH_GROUP_BY` returned 350 groups. The monthly plan scanned the same 2,000,000 rows and grouped to 1,500 month-machine rows. Operator times in DuckDB's plan can overlap under parallel execution, so they are not additive wall-clock totals; compare the plan with the separate interleaved race medians and ranges.

## Compression and refresh

The core homework's zstd result is in `benchmark-results/parquet-validation.json`: Snappy measured 2,323,412 bytes and zstd 1,367,276 bytes, a 41.15% reduction on this machine. Five interleaved warm dashboard runs had medians of 24.772 ms and 22.928 ms respectively, with overlapping ranges (23.759–26.628 ms and 22.796–26.721 ms). Treat this as a measured storage reduction; the timing does not establish a reliable zstd speed advantage. The trade-off is a smaller immutable analytical copy in exchange for compression/decompression work.

**Refresh paragraph (core memo evidence):** After each shift or on a scheduled nightly run, export a consistent SQLite snapshot to a temporary CSV, build a new Parquet file beside the current one, and validate row count, date range, aggregate checksum, and selected grouped results. Replace the published file only after validation succeeds, keeping the previous file until then; if export or validation fails, retain the prior copy and raise an alert. A refresh that stops silently makes reports stale, so publish the source snapshot time and last successful refresh time, alert on a missed deadline, and state the maximum age users should expect. The refresh interval is an operational target, not a guarantee when the schedule, source, or validation fails.

## Human discussion and reflection prompts

- [STUDENT INPUT REQUIRED: What surprised you in the engine race, and why?]
- [STUDENT INPUT REQUIRED: Which nearest-pod prediction or explanation changed after seeing the evidence?]
- [STUDENT INPUT REQUIRED: What peer comparison or defence feedback did you receive?]
- [STUDENT INPUT REQUIRED: What would you choose for your own workload, and what trade-off do you accept?]
- [STUDENT INPUT REQUIRED: Complete `Reflections/ref06a.md`, including how any AI suggestion was checked against code, query output, or a plan.]

## SQLite query plans and comparison

The actual SQLite plans for the same dashboard and monthly SQL are saved in [`benchmark-results/sqlite-explain-query-plan.txt`](./benchmark-results/sqlite-explain-query-plan.txt). They were obtained with SQLite 3.53.1 from `history.db` using a `mode=ro` connection. Both plans report `SCAN report_history` and `USE TEMP B-TREE FOR GROUP BY`; the dashboard filter did not produce an indexed search in this plan. These are SQLite planner descriptions, not measured elapsed times.

The existing DuckDB `EXPLAIN ANALYZE` output reports `READ_PARQUET` followed by `HASH_GROUP_BY`. Both engines scan the two-million-row analytical dataset, but they use different grouping operators and storage paths. The seven-run timings in `sqlite-vs-duckdb.csv` show this machine's observed performance; neither the plan labels nor the timings prove a universal engine advantage. SQLite plans may change with indexes, statistics, schema, query shape, and SQLite version.

## Work arrangement and personal review

The work arrangement recorded for this module is: individual tasks were completed independently, with occasional mutual help; pod tasks were done together with everyone contributing. Add only specific examples that you personally remember.

- [STUDENT INPUT REQUIRED: Which plan detail or measured result most influenced your own engine choice, and why?]
- [STUDENT INPUT REQUIRED: What nearest-pod discussion or peer feedback did you actually receive?]
- [STUDENT INPUT REQUIRED: How did you verify an AI suggestion against a query, plan, code, or measurement?]
- [STUDENT INPUT REQUIRED: Assess your progress against the Module 6a learning goals using your own evidence.]
