# Module 6b decision record — Kortmann

**Status:** Suggested technical decision for each student to review. Measurements are from the recorded local runs; no personal PostgreSQL session or peer defence is claimed.

| Workload | Suggested engine | Evidence and accepted trade-off / failure response |
|---|---|---|
| Sensor/job ingest every 30 seconds; retain committed rows | **SQLite, authoritative** | Module 4 records constraints and UPSERT behavior; Module 6a's 1,000-row boundary results favor SQLite for small writes. Keep backups and verify deployment durability; accept local single-writer coordination. |
| Two-year month-end reports | **DuckDB over validated Parquet copy** | Equivalent 6a results: dashboard medians SQLite 2,343.552 ms / DuckDB 43.281 ms (54.147x); monthly 2,769.866 / 39.437 ms (70.235x). Accept duplicate storage and refresh work. Build beside the published copy, validate before replacement, retain the last known-good copy on failure, and expose snapshot/last-success times plus an agreed freshness limit. |
| Vendor metadata with changing optional fields | **SQLite JSON with validation** | The saved 6b run rejected invalid JSON and recorded extraction/index plans. Keep `json_valid` validation and index stable queried paths; accept weaker field-level typing than dedicated columns. |
| Dashboard session state | **SQLite for mixed writes and relational queries; shelve for exact-key read-heavy use** | Recorded 50,000-key medians: shelve set/get 39.703973/0.687842 s; SQLite set/get 0.217630/3.686192 s. SQLite also supports the saved cross-session `GROUP BY`; it used one transaction while shelf used individual assignments. The `dbm.sqlite3` backend and timings are platform-specific. Choose from the real access mix and concurrency needs. |
| Network clients and concurrent writers | **No engine recommendation until actual PostgreSQL exercise** | This portfolio has no personal server observation. The exercise should capture a query, two-writer behavior, and the instructor's server-stop behavior before adding a measured recommendation. Server coordination adds network, credentials, service availability, and operations dependencies. |

## If Kortmann could run only one engine

**Suggested answer for review: SQLite.** It remains the operational source of record for local ingestion and transactions. Two-year reporting would lose the measured DuckDB analytical advantage and run more slowly in SQLite; the design avoids a second engine and its refresh process. Each student should adopt or change this answer based on the workload and actual discussion.

## Personal adoption

I would use SQLite as the operational source, with DuckDB over validated Parquet for large recurring reports where freshness can be managed. For session state, I would choose SQLite when writes and relational filtering matter, and consider `shelve` only when exact-key reads dominate. This follows the saved write/read measurements, the cross-session SQL query, and the analytical results from Module 6a.

The reflection records group discussion and mutual support, but it does not identify specific peer feedback about this choice or a change of view. No such feedback is claimed here.
