# Reflection 6a — The Analytical Engine (DuckDB)

### Key Take-Away & Advice

- **Key Take-Away:** I learned how DuckDB can be used alongside SQLite for analytical workloads. I also learned how Parquet stores data in a column-oriented format and how compression can reduce storage requirements. Comparing SQLite and DuckDB helped me understand that database performance depends on the type of workload rather than one engine always being faster.
- **Advice:** Pay attention to whether a workload is transactional or analytical before choosing a database engine. It is also important to compare equivalent queries, run repeated benchmarks and inspect execution plans instead of relying only on execution times.

### What Was Good?

- I found expanding the dataset from 200,000 to 2 million rows interesting because it allowed me to work with a larger dataset and compare different analytical approaches.
- Comparing Snappy and Zstandard compression helped me understand how Parquet can reduce storage requirements.
- The SQLite and DuckDB benchmark was useful because it showed how the same analytical task can be executed by different database engines.
- Inspecting execution plans and testing individual inserts and lookups helped me understand that an analytical engine is not necessarily the best option for every database operation.

### What Was Difficult & Where Did I Struggle?

- Understanding the differences between SQLite and DuckDB required some thought, especially when deciding which workloads are better suited to each engine.
- Comparing performance was also challenging because results can be affected by query design, caching, data format and the execution environment.
- Understanding the execution plans required looking beyond the final query result and considering how the database processes the data.
- I also learned that using Parquet and DuckDB creates an additional responsibility to keep analytical data refreshed and avoid relying on outdated results.

### Peer Interaction & Teamwork

- I completed the individual technical tasks independently and occasionally helped other members when they needed clarification or assistance.
- For tasks that required pod discussion or collaboration, we worked together as a group, with everyone contributing to the discussion and sharing their understanding.
- Working together helped us compare our observations and understand why different database engines can be suitable for different workloads.

### Help & Extra Work

- **Help received:** Discussing the analytical engine and benchmark tasks with the group helped me understand the differences between transactional and analytical workloads.
- **Help given:** I supported other members when they needed clarification about the exercises and shared my understanding of the tasks.
- **Contributions:** I worked on expanding the dataset, exporting and compressing data using Parquet, comparing SQLite and DuckDB, inspecting query plans and evaluating the performance of smaller database operations.

### Engineering Decision Log

| Decision | Alternatives considered | Evidence / reason |
|---|---|---|
| SQLite stays the operational source for ingestion and job updates | Move everything to DuckDB | In the 1,000-row boundary test, individual inserts had a median of 1.339 ms in SQLite and 4,396.705 ms in DuckDB, and point lookups 1.838 ms vs 1,688.830 ms. |
| DuckDB over a Parquet copy for two-year reports | Run the reports in SQLite | Seven interleaved runs with equivalent results: dashboard 2,343.552 ms vs 43.281 ms (54.1x), monthly 2,769.866 ms vs 39.437 ms (70.2x). See [`decision.md`](../Module06a/decision.md). |
| zstd compression for the Parquet copy | Default Snappy | 1,367,276 vs 2,323,412 bytes (41.15% smaller). Query medians (22.9 vs 24.8 ms) had overlapping ranges, so I chose zstd for storage, not for speed. |
| Rebuild beside the published copy, validate, then swap; keep the last known-good file on failure | Overwrite the Parquet file directly | A failed export must never publish partial data to the report. |

### AI Assistance & Learning Assessment

- **Verification question:** *Is this a fair comparison?* I only compared queries with equivalent results, interleaved the engines over seven runs, and confirmed with `EXPLAIN ANALYZE` that DuckDB really read all 2,000,000 rows (`READ_PARQUET`) and reduced them with `HASH_GROUP_BY`.
- **AI verification:** I used AI assistance to help understand the database concepts and review technical approaches. I checked the suggestions against the actual SQL queries, execution plans and benchmark results rather than accepting them without verification.
- **Self-assessment:** I can now explain why SQLite and DuckDB are suited to different workloads, how Parquet and compression support analytical processing, and why execution plans and repeated measurements are important when comparing performance. I still need more practice interpreting complex execution plans and evaluating performance differences across larger workloads.
