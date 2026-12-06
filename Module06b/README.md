# Module 6b — Polyglot persistence and the decision

This module runs two local experiments: validated JSON metadata and expression-index plans in SQLite, and the same 50,000 generated session keys/values through Python `shelve` and SQLite. It also documents a manual PostgreSQL comparison and records an evidence-based, provisional engine decision without inventing server, instructor, peer, or personal observations.

The official Module 6b content is provisional; this implementation follows its learning goals while preserving the distinction between core experiments and student/instructor-dependent classroom evidence. The syllabus treats 6b as the second studio in Module 6 and expects its own reflection entry.

## Files

- `json_bench.py` — creates `polyglot.db`, inserts the three course devices, demonstrates JSON functions/operators, tests invalid JSON rejection, and saves actual expression-index plans.
- `kv_compare.py` — repeats 50,000 individual set/get operations, validates all retrieved values, reports the four primary timings separately, identifies the platform dbm backend, measures generated storage, and runs a SQLite cross-session aggregate.
- `engine-notes.md` — observed technical evidence with explicit student/instructor placeholders.
- `shared-observations.md` — reusable, environment-specific JSON, key-value, and database-theory findings for pod review.
- `json-experiment-results.md`, `kv-experiment-results.md` — locally measured output and interpretation.
- `server_comparison.md` — manual PostgreSQL instructions and placeholders; no university connection is attempted by code.
- `theory.md`, `decision-record.md` — practical theory and provisional choices grounded in the experiments.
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

## Personal, group, and instructor evidence

The student's workload choice and learning assessment are documented in `decision-record.md` and `Reflections/ref06b.md`. No specific peer feedback is preserved. The PostgreSQL query and instructor server-stop observations are unavailable because no course server session was recorded. The two-writer behaviour was measured locally on SQLite instead; see [`concurrency-results.md`](./concurrency-results.md).
