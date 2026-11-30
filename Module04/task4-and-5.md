# Task 4: Access Control Without a Server

**1. Exposing a Safe Subset View:**
```text
sqlite> CREATE VIEW machine_health AS
   ...> SELECT s.machine_id, s.metric, MAX(r.value) AS peak, COUNT(*) AS n
   ...> FROM sensor s JOIN reading r USING(sensor_id) GROUP BY s.machine_id, s.metric;
```

**2. Connection-Level Read-Only Test (mode=ro):**
```
PS D:\...\databases_portfolio_sanjay> sqlite3 "file:Module04/edge.db?mode=ro" "DELETE FROM reading;"
Runtime error: attempt to write a readonly database (8)
```

Comparison Note:
On a PostgreSQL server, access control can use roles and grants such as `CREATE ROLE` and `GRANT SELECT`. SQLite has no database-user or per-user grant system; read-only connection options and host operating-system permissions control access to the file. In a multi-tenant application, a shared service process would still need to enforce each end user's authorization in the application layer, because a file ACL distinguishes operating-system identities rather than application users.

# Task 5 (Stretcher): Break Your Own Alarm
The difference between BEFORE and AFTER Triggers:
If we switch the alarm trigger to BEFORE INSERT, the alarm gets written to the alarm table before the reading is actually committed to the primary reading table.

Why AFTER is the right default:
If the primary INSERT INTO reading fails (e.g., due to a STRICT type violation or a CHECK constraint violation), a BEFORE trigger would still execute and log an alarm for a reading that was ultimately rejected by the database. AFTER INSERT guarantees that the alarm is only generated if the primary data was safely written to the disk.
## Access-control recheck (2026-11-29)

The checks used the existing database read-only and a separate temporary file copy for the Windows ACL test. The view query returned:

```text
('cnc-01', 'temp_c', 42.5, 3)
('cnc-01', 'vib_rms', 1.4, 1)
```

A `mode=ro` connection successfully selected all 4 readings; its attempted `DELETE` failed with `attempt to write a readonly database`. On a temporary copy, I added a Windows deny-write ACL for the current user: `SELECT COUNT(*)` returned 4 and a `DELETE` failed with the same read-only database error. The original file ACL was restored before deleting the temporary copy. This confirms both connection-level and Windows file-level write rejection in this environment. Unlike `mode=ro`, an OS ACL applies to every process running under the denied identity; protect the database directory and related files as well when defining a real deployment boundary.

**Transcript gap:** The saved notes do not preserve the exact Windows ACL command or its terminal output. The summary above records the result, but anyone reproducing or submitting command-level proof should add the actual command/session transcript here. Do not reconstruct the command from memory as if it were the original evidence.

```text
STUDENT INPUT REQUIRED — exact ACL evidence
Command used on the temporary copy: [paste actual command]
Identity and target (no secrets): [record actual values]
Observed read/write results: [paste actual output]
Restoration/cleanup output: [paste actual output, if captured]
```
