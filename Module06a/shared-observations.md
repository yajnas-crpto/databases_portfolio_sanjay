# Module 6a shared technical observations

This guide summarizes recorded technical evidence for pod discussion. The measurements are from the saved local run and environment; they do not establish that every pod member ran every task or will see the same timings.

## Data and file-format path

The source `report_jobpart` contains 200,000 rows. The documented pipeline exports those rows to CSV and creates ten 91-day shifted copies, producing 2,000,000 analytical history rows. DuckDB reads the CSV and writes Parquet; the workflow avoids expanding an already-expanded copy a second time. Parquet is columnar, so analytical scans can read selected columns without loading every field in row order.

Saved validation reports equivalent row counts, sums, date bounds, and grouped results. In the recorded file-size comparison, Snappy Parquet was 2,323,412 bytes and Zstandard was 1,367,276 bytes: Zstandard was 41.15% smaller. The warm dashboard medians were 24.772 ms (Snappy) and 22.928 ms (Zstandard), with overlapping ranges. The evidence supports a storage reduction in this run, not a reliable query-speed advantage.

## Analytical comparison and plans

The saved seven-run comparison uses equivalent SQLite and DuckDB queries over 2,000,000 rows, with matching result rows:

| Workload | SQLite median | DuckDB median | Recorded ratio |
|---|---:|---:|---:|
| Dashboard | 2,343.552 ms | 43.281 ms | 54.147x |
| Monthly | 2,769.866 ms | 39.437 ms | 70.235x |

The DuckDB plans record `READ_PARQUET` followed by `HASH_GROUP_BY`. The saved SQLite plans record `SCAN report_history` and `USE TEMP B-TREE FOR GROUP BY` for both queries. These are plans from the recorded SQLite 3.53.1 run, not universal planner behavior.

## Transactional boundary

The separate 1,000-row, seven-run boundary measurement recorded these medians:

| Operation | SQLite | DuckDB |
|---|---:|---:|
| Individual inserts | 1.339 ms | 4,396.705 ms |
| Repeated/batched inserts | 0.704 ms | 4,117.495 ms |
| Point lookup | 1.838 ms | 1,688.830 ms |
| Selective query | 0.025 ms | 3.475 ms |

These local measurements illustrate why the fastest analytical scan does not automatically make an engine the best choice for each small transactional operation. They are not forecasts for other datasets, settings, or machines.

## Shared technical interpretation

The recorded evidence supports keeping authoritative updates and small transactional/point operations in SQLite, while considering DuckDB over Parquet for repeated large analytical scans. This is a proposed workload-based interpretation, not a claim about any individual student's preference. A Parquet copy introduces refresh work and a freshness boundary: export a consistent source snapshot, build and validate a replacement, publish only after validation succeeds, and keep the last known-good copy if refresh fails. Report snapshot and last-success timestamps and agree how old a report may be before it is rejected or marked stale.

## Individual review template

The student's reflection supports using SQLite for transactional operations and DuckDB/Parquet for analytical reporting when refresh and freshness costs are acceptable. It records shared pod work and occasional help but no specific peer comment or changed decision. The measured query and boundary comparisons above are the evidence supporting this workload split.
