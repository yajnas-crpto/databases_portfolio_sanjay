# Task 2: Idempotent Edge Ingestion with UPSERT

**Terminal Output (Double Run Proof):**
```powershell
PS D:\...\databases_portfolio_sanjay> uv run python Module04/ingest.py
Total readings for sensor 1: 3
PS D:\...\databases_portfolio_sanjay> uv run python Module04/ingest.py
Total readings for sensor 1: 3
```

Proof: Running the network ingestion script twice did not duplicate the rows. The ON CONFLICT(sensor_id, ts) clause safely caught the collision and idempotently updated the existing records instead of inserting new ones.


## Safe replay verification (2026-11-29)

The original `edge.db` was left untouched. I backed it up to a temporary database and ran the current script twice against that copy:

```powershell
.venv\Scripts\python.exe Module04\ingest.py --db-path <temporary-copy-of-edge.db>
.venv\Scripts\python.exe Module04\ingest.py --db-path <same-temporary-copy>
```

Both runs printed `Total readings for sensor 1: 3`. The copy began with 4 `reading`, 1 `alarm`, and 1 `audit` rows; afterwards it still had 4 `reading` and 1 `alarm` rows, confirming that the CSV keys did not create duplicate readings or alarms. The `audit` table rose from 1 to 7 because `ON CONFLICT ... DO UPDATE` updates the conflicting readings on every replay, and `trg_reading_audit` records those updates. Thus ingestion is idempotent for the reading contents/count, but replay is not side-effect-free while the audit trigger is enabled. The CLI now accepts `--db-path` (and `--csv-path`) for safe isolated verification; its defaults still point to the existing Module 4 files.
