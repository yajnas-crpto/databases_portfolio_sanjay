# Memo to Lea Winter and Yasmin Kaya — analytical copy decision

**Evidence:** Results in [`benchmark-results/`](./benchmark-results/), generated on the machine and software versions recorded with the runs.

Keep ingestion and transactional job updates in SQLite, and use DuckDB over Parquet for two-year reporting when the measured analytical gain justifies maintaining a copy. In the final seven-run interleaved comparison, the dashboard median was 2,343.552 ms in SQLite and 43.281 ms in DuckDB (54.147x), while the monthly median was 2,769.866 ms and 39.437 ms (70.235x); both returned equivalent results from the same two-million-row dataset. The actual DuckDB plans scanned 2,000,000 rows through `READ_PARQUET` and reduced them with `HASH_GROUP_BY` to 350 dashboard groups or 1,500 month-machine groups. In the 1,000-row transactional boundary experiment, SQLite medians were 1.339 ms for individual inserts, 0.704 ms for repeated inserts, 1.838 ms for point lookups, and 0.025 ms for the selective query, while DuckDB took 4,396.705 ms, 4,117.495 ms, 1,688.830 ms, and 3.475 ms respectively. The Snappy Parquet file was 2,323,412 bytes and zstd was 1,367,276 bytes (41.15% smaller); their interleaved dashboard medians were 24.772 and 22.928 ms with overlapping ranges, so this run shows a storage reduction but no reliable speed claim from the timing difference. Refresh the analytical copy after each shift or nightly by exporting a consistent SQLite snapshot to temporary CSV, rebuilding Parquet, and validating row count, date bounds, total sum, row fingerprint, and selected grouped results before publishing. Keep the last known-good Parquet until validation passes; a failed build or check must leave that copy in service and raise an alert instead of silently publishing partial data. Publish snapshot and last-success timestamps, and agree the acceptable report age with the stakeholder because the schedule is a target, not a guaranteed freshness bound.

**Student defence:** [STUDENT INPUT REQUIRED: Which design would you defend for Kortmann after reviewing your measurements and peer feedback? What did you change, if anything?]

## Proposed technical recommendation for student review

Keep operational ingestion and transactional updates in SQLite as the authoritative source. Use DuckDB over a validated Parquet snapshot for recurring large reports when the saved analytical measurements justify maintaining a second representation. This recommendation follows the recorded dashboard/monthly comparison and the small-write boundary results; it remains a workload proposal for each student to accept or revise, not a personal or pod decision already defended.

For each pod mate:

- My preferred choice: [STUDENT INPUT REQUIRED]
- Actual discussion or feedback, if it happened: [STUDENT INPUT REQUIRED]
- Did that feedback change my view? [STUDENT INPUT REQUIRED]

## Student review prompts

- [STUDENT INPUT REQUIRED: Which engine would you personally choose for Kortmann after reviewing the plans, benchmark ranges, and refresh cost? Explain the trade-off you accept.]
- [STUDENT INPUT REQUIRED: What peer or pod feedback did you receive, and did it change your position?]
- [STUDENT INPUT REQUIRED: What AI-generated suggestion did you verify against the saved SQL, code, query plans, or results? What did the evidence show?]
- [STUDENT INPUT REQUIRED: Assess your progress against Module 6a's learning goals.]
