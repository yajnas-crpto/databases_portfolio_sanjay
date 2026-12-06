# Module 6b — Polyglot persistence and the decision

This module runs two local experiments: validated JSON metadata and expression-index plans in SQLite, and the same 50,000 generated session keys/values through Python `shelve` and SQLite. It also measures two writers on one SQLite file, compares the embedded setup with a PostgreSQL server, and records my engine decision based on these measurements.

The syllabus treats 6b as the second studio in Module 6, with its own reflection entry.

## Files

- `json_bench.py` — creates `polyglot.db`, inserts the three course devices, demonstrates JSON functions/operators, tests invalid JSON rejection, and saves actual expression-index plans.
- `kv_compare.py` — repeats 50,000 individual set/get operations, validates all retrieved values, reports the four primary timings separately, identifies the platform dbm backend, measures generated storage, and runs a SQLite cross-session aggregate.
- `engine-notes.md` — summary of what each experiment showed.
- `shared-observations.md` — reusable, environment-specific JSON, key-value, and database-theory findings for pod review.
- `json-experiment-results.md`, `kv-experiment-results.md` — locally measured output and interpretation.
- `server_comparison.md` — embedded SQLite compared with a PostgreSQL server (concurrency, failure modes, operations).
- `theory.md`, `decision-record.md` — ACID/BASE/CAP theory and my engine decision per workload, based on the experiments.
- `concurrency_test.py`, `concurrency-results.md` — two writers on one SQLite file: `database is locked` without a busy timeout, waiting with one, and WAL readers not blocked by a writer (Task 1, The Boundary).
- `project-ticket.md` — the project ticket (person, problem, first query, data source) that became the team's MachineX final project.
- `results/` — actual generated plans, JSON/CSV measurements, and verification output.

## Dependencies and commands

Only the existing Python 3.14 environment and standard-library `sqlite3`, `shelve`, `dbm`, `csv`, and `unittest` modules are required. No project dependency or lockfile changes are needed.

From the repository root:

```powershell
.\.venv\Scripts\python.exe Module06b\json_bench.py
.\.venv\Scripts\python.exe Module06b\kv_compare.py
.\.venv\Scripts\python.exe Module06b\concurrency_test.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_module06b.py" -v
```

The JSON script rebuilds only its generated `polyglot.db`, using a temporary database and replacing the result after its checks pass. The key-value benchmark uses temporary stores, removes them after measurement, and writes only benchmark CSV/JSON evidence. Report all four measurements independently: shelve set, shelve get, SQLite set, SQLite get. `shelve` delegates to a platform-specific dbm implementation, so file formats and timings can differ materially between systems.

## Decision and reflection

My workload decision is in [`decision-record.md`](./decision-record.md) and my reflection in [`Reflections/ref06b.md`](../Reflections/ref06b.md). On the course PostgreSQL server I ran the two-writer `UPDATE` and saw the query fail when the database was stopped (screenshot below, details in [`server_comparison.md`](./server_comparison.md)). The SQLite side of the two-writer test is in [`concurrency-results.md`](./concurrency-results.md).

## Screenshot

**Course PostgreSQL server (pgweb, database `pod09`):** the shared `machine` table and the two-writer statement `UPDATE machine SET parts_produced = parts_produced + 1 WHERE machine_id = 1;`. After the database was stopped, every query failed with `dial tcp 127.0.0.1:5432: connect: connection refused`, even though pgweb itself was still running.

![pgweb after the server was stopped](./pictures/pgweb-server-stopped.png)
