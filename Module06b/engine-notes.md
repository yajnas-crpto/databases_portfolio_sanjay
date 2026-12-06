# Module 6b — engine notes

## Local experiments completed

- **SQLite JSON:** `json_bench.py` created a `STRICT` `device` table with `CHECK(json_valid(meta))`, inserted the three course examples, exercised `json_extract`, `->>`, and `json_each`, rejected malformed JSON, and saved actual `EXPLAIN QUERY PLAN` output. See [`results/json-query-plans.txt`](./results/json-query-plans.txt). The query predicates use the same vendor path and value; whether the expression index is selected is reported from the configured SQLite planner, not assumed.
- **Session state:** `kv_compare.py` used the same 50,000 keys/values and individual set/get patterns in `shelve` and SQLite. It validates every read, records the dbm backend, storage sizes, and median/min/max for each of the four primary measurements. See [`results/kv-results.csv`](./results/kv-results.csv) and [`results/kv-results.json`](./results/kv-results.json).
- **SQLite-only relational operation:** the benchmark groups structured session attributes by `filter_city`. This is a direct SQL aggregate; a simple shelf key/value interface would need application code to read and parse values.

## Real server and classroom observations

No personal PostgreSQL session or instructor demonstration is recorded here. The exercise is intended to show server-side access for multiple clients, transaction coordination when writers overlap, and the impact of server/network unavailability. These are expected learning points, not observed outcomes. Pod mates can reuse the record below and enter only their own actual results.

| Exercise | Actual context/output | Observation and interpretation |
|---|---|---|
| Assigned query | Not recorded: no course-server session or query output is present. | Unavailable without the actual course exercise. |
| Two-writer activity | Server run not recorded. Measured locally on one SQLite file instead: [`concurrency-results.md`](./concurrency-results.md). | Second writer gets `database is locked` without a busy timeout, waits and succeeds with one; in WAL mode readers are not blocked. |
| Instructor server stop | Not recorded: no client failure/recovery observation is present. | Unavailable without the instructor demonstration. |

The student's reflection records occasional group clarification and discussion of database choices, but no specific neighboring-pod comparison or feedback about the decision is preserved. The reflection also says AI suggestions were checked against experiment results, SQL, and plans; no particular generated suggestion is identified. Personal engine reasoning is summarized in [`decision-record.md`](./decision-record.md). No PostgreSQL server was configured or contacted by the local scripts.
