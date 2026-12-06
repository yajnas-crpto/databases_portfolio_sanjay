# Task 7: LLM-Assisted SQL Profiling

### 1. The Prompt Used
Here is my SQLite table: readings(ts TEXT, machine TEXT, temp_c REAL, vib_rms REAL, spindle_load REAL). Write a query that returns, for each machine, the average spindle load for readings taken overnight (after 18:00), ordered by average load descending.

### 2. The Generated SQL
```sql
SELECT machine, AVG(spindle_load) AS avg_spindle_load
FROM readings
WHERE TIME(ts) > '18:00:00'
GROUP BY machine
ORDER BY avg_spindle_load DESC;
```

### 3. EXPLAIN QUERY PLAN Output
```text
QUERY PLAN
|--SCAN readings
|--USE TEMP B-TREE FOR GROUP BY
`--USE TEMP B-TREE FOR ORDER BY
```

### 4. Verification Paragraph
The model successfully generated a syntactically correct query using `GROUP BY`, `AVG`, and `ORDER BY DESC` to calculate average spindle loads. However, it relied on the `TIME()` function over a raw text timestamp column (`ts`), which forced a full-table scan (`SCAN readings`) and would fail to correctly isolate overnight hours that cross midnight. I verified its behavior by running `EXPLAIN QUERY PLAN` in the SQLite shell to profile its execution performance.

### 5. Actual result and edge-case evidence

The original query was run read-only against the saved telemetry database on 30 November 2026. Its output was:

```text
cnc-03|60.434039449923603
cnc-01|60.368453951937767
cnc-02|60.357216280038891
Run Time: real 0.042572 user 0.015625 sys 0.015625
```

The plan confirms a full scan and temporary grouping/ordering:

```text
QUERY PLAN
|--SCAN readings
|--USE TEMP B-TREE FOR GROUP BY
`--USE TEMP B-TREE FOR ORDER BY
```

The prompt describes an overnight period, so after-midnight times should also be included. For this explanation, the window is defined as 18:00 inclusive through 06:00 exclusive. This corrected query was run against the same database:

```sql
SELECT machine, AVG(spindle_load) AS avg_spindle_load
FROM readings
WHERE TIME(ts) >= '18:00:00' OR TIME(ts) < '06:00:00'
GROUP BY machine
ORDER BY avg_spindle_load DESC;
```

```text
cnc-02|60.205309027777773
cnc-03|60.202458333333333
cnc-01|60.184864583333336
Run Time: real 0.104113 user 0.031250 sys 0.000000
```

The timestamp edge check returned `in_overnight = 1` at 18:00, 23:59:57, 00:00, and 05:59:57, and `0` at 06:00. Each timestamp appeared three times, once for each machine. The original predicate `TIME(ts) > '18:00:00'` excludes midnight-to-06:00 readings; the corrected predicate includes that interval. Both plans scan this table because there is no index on the time expression. These timings are this run's CLI measurements, not a general performance claim.
