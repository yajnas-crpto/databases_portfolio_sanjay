# Reflection 7 — Final Project: MachineX

**Team repository:** [Databases-Final-Project-Repository](https://github.com/Emannual20/Databases-Final-Project-Repository/tree/main) (project folder `MachineX-schema/`)
**Project ticket:** [Module06b/project-ticket.md](../Module06b/project-ticket.md)

### My Role and Contribution

- **Role:** schema architect and Pod A lead, recorded in the team's [`docs/team.md`](https://github.com/Emannual20/Databases-Final-Project-Repository/blob/main/MachineX-schema/docs/team.md).
- **Owned files:** `schema.sql`, its tests and the schema documentation.
- **Logged contribution:** schema v2 with 10 tables, `CHECK` constraints, composite foreign keys and 55 tests. The team later extended it to v3 by adding the company tables (plants, machine types, product series, supply links).

### Engineering Decision Log

These are the schema decisions documented in the team's [`docs/schema.md`](https://github.com/Emannual20/Databases-Final-Project-Repository/blob/main/MachineX-schema/docs/schema.md) that apply directly to my part of the project.

| Decision | Alternatives considered | Evidence / reason |
|---|---|---|
| Composite foreign keys that carry `machine_id`, for example `work_order (alert_id, machine_id)` → `alert (alert_id, machine_id)` | Simple foreign keys on the id alone | The database itself proves that an alert, its work order and the maintenance event all belong to the same machine. The cost is an extra `UNIQUE (<id>, machine_id)` on the referenced tables. |
| `ON DELETE RESTRICT` on every foreign key | `ON DELETE CASCADE` | Deleting a machine must never silently remove its telemetry, failure and maintenance history. |
| Surrogate integer primary keys plus `UNIQUE` natural keys | Natural keys only, or `WITHOUT ROWID` tables | Joins stay on small integers, while duplicates of the real-world key are still rejected. |
| Status values in `CHECK`; legal status transitions in triggers | Enforce transitions with `CHECK` only | A `CHECK` only sees the new row, not the old status, so it cannot reject a jump such as `requested` → `closed`. The transition triggers are still open work in the team backlog. |
| One SQLite file on the maintenance office PC, monthly Parquet export for DuckDB, no server | PostgreSQL server | One writer, offline shop-floor network. This follows my Module 6b decision record and the [concurrency test](../Module06b/concurrency-results.md). |

### AI Verification

- **Verification question:** *When AI-assisted changes touch the schema, do the constraints still hold on real and on deliberately dirty data?*
- **Evidence recorded by the team** in [`docs/ai-log.md`](https://github.com/Emannual20/Databases-Final-Project-Repository/blob/main/MachineX-schema/docs/ai-log.md): after the v3 changes, 90 tests passed; the real dataset (876,100 telemetry rows) loaded with 0 quarantined rows; a second ingest run inserted 0 rows; and the dirty fixture quarantined exactly 12 rows.
- **Errors the log records as caught:** row counting with `total_changes` (wrong after a rollback), a connection left open on errors in `ingest.py`, and a demo date on which the headline machine ranked 11th instead of 1st.
