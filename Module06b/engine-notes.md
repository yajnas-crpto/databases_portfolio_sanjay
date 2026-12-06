# Module 6b — engine notes

## Local experiments completed

- **SQLite JSON:** `json_bench.py` created a `STRICT` `device` table with `CHECK(json_valid(meta))`, inserted the three course examples, exercised `json_extract`, `->>`, and `json_each`, rejected malformed JSON, and saved actual `EXPLAIN QUERY PLAN` output. See [`results/json-query-plans.txt`](./results/json-query-plans.txt). The query predicates use the same vendor path and value; whether the expression index is selected is reported from the configured SQLite planner, not assumed.
- **Session state:** `kv_compare.py` used the same 50,000 keys/values and individual set/get patterns in `shelve` and SQLite. It validates every read, records the dbm backend, storage sizes, and median/min/max for each of the four primary measurements. See [`results/kv-results.csv`](./results/kv-results.csv) and [`results/kv-results.json`](./results/kv-results.json).
- **SQLite-only relational operation:** the benchmark groups structured session attributes by `filter_city`. This is a direct SQL aggregate; a simple shelf key/value interface would need application code to read and parse values.

## Concurrency and server comparison

- **Two writers on one SQLite file:** without a busy timeout the second writer fails with `database is locked`; with a 5 s timeout it waits about 0.5 s and then commits; in WAL mode a reader is not blocked by an open write transaction. See [`concurrency-results.md`](./concurrency-results.md).
- **Course PostgreSQL server:** I connected through pgweb (database `pod09`, table `machine`) and ran the two-writer `UPDATE`. When the database was stopped, the query failed with `connection refused` while pgweb kept running ([screenshot](./pictures/pgweb-server-stopped.png)). The full comparison is in [`server_comparison.md`](./server_comparison.md).
- **Decision:** my engine choice per workload is in [`decision-record.md`](./decision-record.md).
