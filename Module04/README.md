# Module 4: Data Integrity, Constraints & Edge Triggers

This module covers deploying data integrity directly at the edge, where no server is available to validate incoming IoT telemetry. It focuses on constraints, derived data, and event triggers in SQLite.

## 🎯 Learning Goals

1. Create tables with `NOT NULL`, `UNIQUE`, `CHECK`, `PRIMARY KEY`, `FOREIGN KEY`, and **[`STRICT` typing](./setup.sql)**.
2. Use **[generated columns](./task1-constraints.md)** to derive values at the engine instead of in application code.
3. Write **[triggers](./task3-triggers.md)** that enforce domain rules and maintain audit/rollup tables automatically.
4. Use **[DML correctly](./task2-ingest.md)**, including `UPSERT` (`ON CONFLICT`) for repeatable edge ingestion.
5. Reason about **[access control](./task4-and-5.md)** and how server grants differ from local file permissions.

## File Overview
* `integrity-notes.md`: Pod study notes on integrity layers.
* `setup.sql`: The strict edge telemetry schema.
* `task1-constraints.md`: Proof of constraint rejections.
* `readings.csv` & `ingest.py`: Dummy data and Python ingestion script.
* `task2-ingest.md`: Proof of idempotent edge ingestion using UPSERT.
* `task3-triggers.md`: Proof of alarm and audit triggers firing.
* `task4-and-5.md`: Access control comparisons and BEFORE vs AFTER trigger analysis.

## Reflection

[Reflection 4](../Reflections/ref04.md)
