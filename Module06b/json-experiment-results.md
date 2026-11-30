# JSON metadata experiment

## Method

`json_bench.py` creates a fresh generated `polyglot.db` with `device_id INTEGER PRIMARY KEY`, `name TEXT NOT NULL`, and `meta TEXT NOT NULL CHECK(json_valid(meta))` in a `STRICT` table when the installed SQLite supports it. It inserts the three records from the course specification, queries the vendor with `json_extract`, firmware with `->>`, and object keys with `json_each`. It then creates the expression index on `json_extract(meta,'$.vendor')`, checks an invalid-JSON insert is rejected, and captures plans for two equivalent filters on `$.vendor = 'Fanuc'`.

## Actual results

The actual run used SQLite **3.53.1**, which created the table as `STRICT`; it returned three vendors (`Siemens`, `Fanuc`, `Arburg`), three keys for `cnc-01`, and `cnc-02` for both equivalent vendor filters. The malformed JSON insert failed with `CHECK constraint failed: json_valid(meta)`. The captured plan used `SEARCH device USING INDEX ix_device_vendor (<expr>=?)` for `json_extract(meta,'$.vendor')` and `SCAN device` for `meta ->> '$.vendor'`. Full machine output and plans are in [`results/json-experiment.json`](./results/json-experiment.json) and [`results/json-query-plans.txt`](./results/json-query-plans.txt).

SQLite expression indexes are matched to expressions in a query; logically equivalent spellings are not guaranteed to match the indexed expression. This experiment uses the same JSON path and filter value for `json_extract(meta,'$.vendor')` and `meta ->> '$.vendor'`, then reports the actual planner behavior. No fixed plan result is asserted in the documentation.

## Personal interpretation

SQLite successfully stored vendor metadata as JSON in a single `meta` column. Using `json_extract()`, I could retrieve individual values without changing the database schema. I also used `json_each()` to expand JSON objects into individual key-value rows.

The query using `json_extract(meta, '$.vendor')` produced `SEARCH device USING INDEX`, whereas the query using `meta ->> '$.vendor'` produced `SCAN device`. SQLite expression indexes require the query expression to match the indexed expression. Since `meta ->> '$.vendor'` differs from `json_extract(meta, '$.vendor')`, SQLite did not use the existing index for that query.

The `json_valid(meta)` CHECK constraint rejected invalid JSON, and the database integrity check returned `ok`.
