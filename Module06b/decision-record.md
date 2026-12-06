# Module 6b decision record — Kortmann

**Status:** My decision, based on the measurements from my local runs in Module 6a and 6b.

| Workload | Suggested engine | Evidence and accepted trade-off / failure response |
|---|---|---|
| Sensor/job ingest every 30 seconds; retain committed rows | **SQLite, authoritative** | Module 4 records constraints and UPSERT behavior; Module 6a's 1,000-row boundary results favor SQLite for small writes. Keep backups and verify deployment durability; accept local single-writer coordination. |
| Two-year month-end reports | **DuckDB over validated Parquet copy** | Equivalent 6a results: dashboard medians SQLite 2,343.552 ms / DuckDB 43.281 ms (54.147x); monthly 2,769.866 / 39.437 ms (70.235x). Accept duplicate storage and refresh work. Build beside the published copy, validate before replacement, retain the last known-good copy on failure, and expose snapshot/last-success times plus an agreed freshness limit. |
| Vendor metadata with changing optional fields | **SQLite JSON with validation** | The saved 6b run rejected invalid JSON and recorded extraction/index plans. Keep `json_valid` validation and index stable queried paths; accept weaker field-level typing than dedicated columns. |
| Dashboard session state | **SQLite for mixed writes and relational queries; shelve for exact-key read-heavy use** | Recorded 50,000-key medians: shelve set/get 39.703973/0.687842 s; SQLite set/get 0.217630/3.686192 s. SQLite also supports the saved cross-session `GROUP BY`; it used one transaction while shelf used individual assignments. The `dbm.sqlite3` backend and timings are platform-specific. Choose from the real access mix and concurrency needs. |
| Network clients and concurrent writers | **SQLite while there is one writer; PostgreSQL once several machines write** | My local test: without a busy timeout a second writer fails with `database is locked`; with a 5 s timeout it waited about 0.5 s and committed; in WAL mode readers were not blocked ([`concurrency-results.md`](./concurrency-results.md)). A server adds network, credential and availability dependencies ([`server_comparison.md`](./server_comparison.md)). |

## If Kortmann could run only one engine

**My answer: SQLite.** It remains the operational source of record for local ingestion and transactions. Two-year reporting would lose the measured DuckDB analytical advantage and run more slowly in SQLite, but the design avoids a second engine and its refresh process.

## Personal adoption

I would use SQLite as the operational source, with DuckDB over validated Parquet for large recurring reports where freshness can be managed. For session state, I would choose SQLite when writes and relational filtering matter, and consider `shelve` only when exact-key reads dominate. This follows the saved write/read measurements, the cross-session SQL query, and the analytical results from Module 6a.
