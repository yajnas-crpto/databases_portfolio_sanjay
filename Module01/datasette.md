# Task 10: Datasette Facets, Filters, and JSON API

## Saved dataset counts

The read-only query against `telemetry.db` returned 57,600 readings for each machine (`cnc-01`, `cnc-02`, and `cnc-03`), 172,800 total; this agrees with the saved screenshots. The database file is 10,526,720 bytes and the generated CSV is 7,776,040 bytes on my laptop.

The telemetry generator documents the scenario as one reading every three seconds per machine for two days. `generate_telemetry.py` therefore defines 57,600 readings per machine and 172,800 overall. The generated `telemetry.csv` is a reproducible data artifact; the screenshots and saved query output are the compact portfolio evidence.

### 1. URLs Used
- **Filtered Table View:** `http://127.0.0.1:8001/telemetry/readings?machine__exact=cnc-01`
- **Faceted View:** `http://127.0.0.1:8001/telemetry/readings?_facet=vib_rms&_facet=machine`
- **JSON API View:** `http://127.0.0.1:8001/telemetry/readings.json?_size=5`

![Datasette table view](./pictures/datasette-view.png)

![Datasette JSON view](./pictures/datasette-view-json.png)

### 2. Overview
Datasette automatically maps URL query parameters to SQL clauses, allowing seamless transitions between HTML web views and structured JSON API responses without requiring custom web server code.

### 3. Query-output and timing evidence

[`queries.sql`](./queries.sql) contains the three Module 1 queries. `result.json` preserves the maximum-vibration output; the outputs and shell timings below were recorded from a read-only SQLite 3.53.4 session on 30 November 2026.

```text
Query 1 — readings per machine:
cnc-01|57600
cnc-02|57600
cnc-03|57600
Run Time: real 0.088601 user 0.031250 sys 0.015625

Query 2 — peak vibration per machine:
cnc-01|2.398
cnc-02|3.168
cnc-03|2.55
Run Time: real 0.137294 user 0.046875 sys 0.015625

Query 3 — readings over 2.0 mm/s:
11714
Run Time: real 0.025424 user 0.015625 sys 0.000000
```

### 4. Scenario and cost payer

The course scenario describes 90,000 readings per day, a shop-floor dashboard, and a weekly report. Those users create recurring storage and processing needs. In a cloud-hosted version, the shop or organization operating the service would ordinarily pay the provider's usage charges, directly or through its vendor; a locally operated SQLite database avoids a per-query cloud bill but still uses hardware, storage, maintenance, and staff time. No price estimate or actual bill is documented here.
