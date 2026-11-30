# Task 10: Datasette Facets, Filters, and JSON API

## Saved dataset counts

The saved Datasette screenshots show 57,600 readings for each machine (`cnc-01`, `cnc-02`, and `cnc-03`), 172,800 total. These are counts visible in the saved screenshots, not newly queried during this documentation update.

The telemetry generator documents the scenario as one reading every three seconds per machine for two days. `generate_telemetry.py` therefore defines 57,600 readings per machine and 172,800 overall. The generated `telemetry.csv` is a reproducible data artifact; the screenshots and saved query output are the compact portfolio evidence.

### 1. URLs Used
- **Filtered Table View:** `http://127.0.0.1:8001/telemetry/readings?machine__exact=cnc-01`
- **Faceted View:** `http://127.0.0.1:8001/telemetry/readings?_facet=vib_rms&_facet=machine`
- **JSON API View:** `http://127.0.0.1:8001/telemetry/readings.json?_size=5`

### 2. Overview
Datasette automatically maps URL query parameters to SQL clauses, allowing seamless transitions between HTML web views and structured JSON API responses without requiring custom web server code.

### 3. Query-output and timing evidence

[`queries.sql`](./queries.sql) contains two queries (count by machine and maximum vibration by machine). [`result.json`](./result.json) preserves only the maximum-vibration query output. A saved output for the count query and timing records for both queries are not present here.

```text
STUDENT INPUT REQUIRED — if three query outputs/timings are required
Query 1: [SQL, actual output, actual Run Time]
Query 2: [SQL, actual output, actual Run Time]
Query 3: [SQL, actual output, actual Run Time]
Environment: [SQLite version / command used, if available]
```

### 4. Scenario and cost payer

The course scenario describes 90,000 readings per day, a shop-floor dashboard, and a weekly report. Those users create recurring storage and processing needs. In a cloud-hosted version, the shop or organization operating the service would ordinarily pay the provider's usage charges, directly or through its vendor; a locally operated SQLite database avoids a per-query cloud bill but still uses hardware, storage, maintenance, and staff time. No price estimate or actual bill is documented here.
