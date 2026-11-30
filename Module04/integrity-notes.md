## Task A: Pod study — Integrity Has Layers

| Layer | Question it answers | SQL mechanism |
|---|---|---|
| **Entity integrity** | Is every row identifiable and complete? | `PRIMARY KEY`, `NOT NULL`, `UNIQUE` |
| **Referential integrity** | Do relationships point at things that exist? | `FOREIGN KEY` and `ON DELETE`/`ON UPDATE` actions |
| **Semantic (domain) integrity** | Does each value make sense for the application? | `CHECK`, generated columns, triggers |

### Unconstrained table

SQLite's ordinary tables use type affinity: a declared type guides conversion, but without constraints the table can still accept values outside the intended domain. In the saved table output, `hot` was stored in the `REAL`-affinity `value` column as text, while numeric-looking `'9000'` was converted and displayed as `9000.0`.

The additional row recorded in the pasted transcript was:

```sql
INSERT INTO t VALUES (0, 'sensor', '9000');
```

It appeared as `sensor_id = 0`, `metric = 'sensor'`, and `value = 9000.0`. The displayed output shows numeric conversion for this value; it does not show `'9000'` stored as text.

### Constrained table

The constrained version adds a primary key, required fields, allowed metrics, a value range, and `STRICT` typing:

```sql
CREATE TABLE t2 (
    reading_id INTEGER PRIMARY KEY,
    sensor_id  INTEGER NOT NULL,
    metric     TEXT NOT NULL
               CHECK (metric IN ('temp_c', 'vib_rms', 'spindle_load')),
    value      REAL NOT NULL
               CHECK (value BETWEEN -273.15 AND 5000)
) STRICT;
```

The original three-value `INSERT INTO t2 VALUES (...)` did not test those constraints: `t2` has four columns, so SQLite reported that four columns were present but only three values were supplied. Use a column list to omit the auto-assigned `reading_id`, as in the saved tests.

The saved single-row test with `value = 9000` failed with:

```text
CHECK constraint failed: value BETWEEN -273.15 AND 5000
```

A valid row was inserted with:

```sql
INSERT INTO t2(sensor_id, metric, value) VALUES (1, 'temp_c', 90);
```

The saved table output shows `reading_id = 1`, `sensor_id = 1`, `metric = temp_c`, and `value = 90.0`. The pasted transcript does not show separate single-row results for the invalid metric or text value; do not infer those outputs from the failed three-value statement.

## Task B: Share with another pod

**Most surprising thing the pod recorded:** An unconstrained `REAL`-affinity column accepted `hot`; `typeof()` showed that the value was stored as text. SQLite attempts affinity conversions, but without stricter rules it can retain values of another storage class. A numeric-looking string such as `'7'` can convert to a number, while nonnumeric text such as `'abc'` remains text.

**Hardest constraint recorded:** `CHECK` behavior with `NULL`. Confirm this matches your pod's discussion; replace it with the actual hardest constraint if your pod identified a different one. A `CHECK (value BETWEEN -273.15 AND 5000)` can accept `NULL`, because the condition evaluates to unknown rather than false. Pair it with `NOT NULL` when null values are not allowed.

Other examples discussed were that `UNIQUE (sensor_id, metric)` permits multiple rows containing `NULL` in a key column, and that a `STRICT` integer column may losslessly convert text `'1.0'` to integer `1` while rejecting `1.5`.

**What the other pod reported**

**Agreed points:**

- `STRICT`, `NOT NULL`, `CHECK`, and `UNIQUE` catch different kinds of invalid data; one does not replace the others.
- A `CHECK` on a nullable column does not reject `NULL`; pair it with `NOT NULL` when required.
- `UNIQUE` treats `NULL` values as distinct for uniqueness checks.
- A range check blocks values outside the chosen range, but cannot distinguish a plausible value from an implausible one that still falls inside it; for example, `4999 °C` passes the stated range.

**Unresolved questions:**

- Should plausible ranges be set per metric, using a `CHECK` with `CASE` or a trigger?
- Is it acceptable for `STRICT` to convert `'1.0'` to `1` in an integer column?
