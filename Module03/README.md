    # Module 3 — LLM-Assisted SQL & Query Profiling

This module covers advanced DQL queries, query profiling, and relational algebra. The saved SQL and plans document query behavior; performance claims require raw measurements and equivalent results.

## 🎯 Learning Goals
1. Build complex **[DQL queries](./task1-profiling.md)**: joins, aggregation with `GROUP BY`/`HAVING`, subqueries, and window functions.
2. Read **[`EXPLAIN QUERY PLAN`](./task1-profiling.md)** as *primary evidence*: say what the engine will do for a given query, tell a `SCAN` from a `SEARCH`, and a table lookup from a covering index.
3. **[Benchmark](./benchmark-results.md)** the effect of an index and explain when the planner ignores one.
4. Generate a query with an **[LLM, then verify it](./task1-profiling.md)**: correctness, performance, and edge cases.
5. **[Prevent SQL injection](./injection_demo.py)** with bound parameters and demonstrate why string concatenation is exploitable.

The course's pod Tasks A–C and the individual studio Tasks 1–4 are different evidence. [`sql-notes.md`](./sql-notes.md) contains shared pod notes; [`task4-relational-algebra.md`](./task4-relational-algebra.md) is the individual algebra explanation. One saved plan claim in the pod notes has an unidentified database and conflicts with the documented schemas, as explained in that file.

## 📝 Task Execution & Evidence

*Note: For this module, Jomarie was absent. However, our pod welcomed a new permanent member, Myo Min Lin, and was joined by a temporary member, [Isa Babayev](https://github.com/isa-babayev-ibabayev). We split the conceptual workstreams using a Divide & Conquer strategy.*

### Divide & Conquer Pod Study (Tasks A, B, C)
My repository serves as the central hub for our pod's shared workstream results. I took the "Plan Vocabulary" workstream, defining `SCAN`, `SEARCH`, and `COVERING` indexes, while my pod mates (Sebastian, Myo, and Isa) handled Relational Algebra, Clause Order, and Tuning/Security. 
* **Shared Evidence:** [sql-notes.md](./sql-notes.md)

### LLM Generation & Query Profiling (Task 1)
I prompted an LLM to generate a complex aggregation query, predicted the execution plan, and then verified it using `EXPLAIN QUERY PLAN` to check for full table scans.
* **Evidence:** [task1-profiling.md](./task1-profiling.md)

### Index Benchmarking (Task 2)
[`bench.py`](./bench.py) compares read-only source data using isolated temporary copies. The recorded three-run comparison, raw samples, plans, and result-equivalence checks are in [`benchmark-results.md`](./benchmark-results.md) and [`benchmark-run.json`](./benchmark-run.json).
* **Database Setup:** [setup.sql](./setup.sql)
* **Python Benchmark:** [bench.py](./bench.py)
* **Results & Proof:** [benchmark-results.md](./benchmark-results.md)

### Security: SQL Injection (Task 3)
The demonstration code contrasts a string-built query with a bound-parameter query using the classic `' OR '1'='1` payload. The actual output and explanation are in [`injection-notes.md`](./injection-notes.md).
* **Evidence:** [injection_demo.py](./injection_demo.py) and [injection notes and captured output](./injection-notes.md)

### Individual relational algebra (Task 4)

* **Evidence:** [task4-relational-algebra.md](./task4-relational-algebra.md), based on the individual dashboard query and its saved plan.

### Stretcher Task (Task 5)
I rewrote a standard `GROUP BY` report using both a Correlated Subquery and a modern Window Function (`OVER (PARTITION BY ...)`).
* **Evidence:** [window-stretcher.sql](./window-stretcher.sql)

## 📸 Screenshots

**Plan safari on `legacy.db`:** with `ix_job_tech` the equality filter becomes `SEARCH maint_job USING INDEX ix_job_tech (technician=?)`, while `LIKE '%ei%'` still falls back to `SCAN maint_job` (the failed-index case). The screenshot also shows a syntax error I fixed: the `CREATE INDEX` statement was missing its semicolon.

![EXPLAIN QUERY PLAN: SEARCH with ix_job_tech, SCAN for LIKE](./pictures/plan-safari-ix-job-tech.png)

**Setup check:** `warehouse.db` built from `setup.sql` with 60,000 orders and 240,000 order lines.

![warehouse.db row counts](./pictures/warehouse-row-counts.png)

**Injection drill:** the f-string version returns every customer for the payload `' OR '1'='1`, the bound-parameter version returns nothing.

![injection_demo.py output](./pictures/injection-demo-output.png)

## 🧠 Reflection
* **Module 3 Logbook Entry:** [Reflection 3](../Reflections/ref03.md)
