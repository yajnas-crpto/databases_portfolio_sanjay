# Module 6b — engine notes

## Local experiments completed

- **SQLite JSON:** `json_bench.py` created a `STRICT` `device` table with `CHECK(json_valid(meta))`, inserted the three course examples, exercised `json_extract`, `->>`, and `json_each`, rejected malformed JSON, and saved actual `EXPLAIN QUERY PLAN` output. See [`results/json-query-plans.txt`](./results/json-query-plans.txt). The query predicates use the same vendor path and value; whether the expression index is selected is reported from the configured SQLite planner, not assumed.
- **Session state:** `kv_compare.py` used the same 50,000 keys/values and individual set/get patterns in `shelve` and SQLite. It validates every read, records the dbm backend, storage sizes, and median/min/max for each of the four primary measurements. See [`results/kv-results.csv`](./results/kv-results.csv) and [`results/kv-results.json`](./results/kv-results.json).
- **SQLite-only relational operation:** the benchmark groups structured session attributes by `filter_city`. This is a direct SQL aggregate; a simple shelf key/value interface would need application code to read and parse values.

## Real server and classroom observations

No personal PostgreSQL session or instructor demonstration is recorded here. The exercise is intended to show server-side access for multiple clients, transaction coordination when writers overlap, and the impact of server/network unavailability. These are expected learning points, not observed outcomes. Pod mates can reuse the record below and enter only their own actual results.

| Exercise | Actual context/output | Observation and interpretation |
|---|---|---|
| Assigned query | [STUDENT INPUT REQUIRED] | [STUDENT INPUT REQUIRED] |
| Two-writer activity | [STUDENT INPUT REQUIRED: which operation waited/committed and final state] | [STUDENT INPUT REQUIRED] |
| Instructor server stop | [STUDENT INPUT REQUIRED: what clients actually experienced] | [STUDENT INPUT REQUIRED] |

- [STUDENT INPUT REQUIRED: Actual PostgreSQL observation — what became easier? Include what you ran and where.]
- [STUDENT INPUT REQUIRED: Actual PostgreSQL observation — what became harder? Include the connection or administration step you experienced.]
- [STUDENT INPUT REQUIRED: Actual PostgreSQL observation — what happened during the instructor’s server-stop demonstration? Do not fill this until observed.]
- [STUDENT INPUT REQUIRED: Neighbouring-pod discussion or result comparison.]
- [STUDENT INPUT REQUIRED: Personal engineering judgment after comparing evidence.]
- [STUDENT INPUT REQUIRED: How any AI-generated suggestion was checked against SQL output, a plan, documentation, or measurements.]

No PostgreSQL server was configured or contacted by the local scripts. These placeholders intentionally distinguish runnable local evidence from instructor- and student-dependent observations.
