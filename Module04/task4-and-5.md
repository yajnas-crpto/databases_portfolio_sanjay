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
With a BEFORE trigger, its body runs before the new reading is stored. That does not mean a trigger side effect survives if the reading is rejected: the trigger's write is part of the same SQL statement.

Why AFTER is the right default:
In the documented test, inserting `value = 9000` fired the BEFORE trigger, then failed the `CHECK` constraint. SQLite aborted the statement and rolled back the alarm write, so no phantom alarm remained. An AFTER INSERT trigger is still the clearer default when an alarm should describe a successfully accepted reading: it runs only after the row passes the constraints and is inserted. This conclusion follows the saved failure output, which reported the CHECK error and no new alarm row.
## Access-control recheck (2026-11-29)

The checks used the existing database read-only and a separate temporary file copy for the Windows ACL test. The view query returned:

```text
('cnc-01', 'temp_c', 42.5, 3)
('cnc-01', 'vib_rms', 1.4, 1)
```

A `mode=ro` connection successfully selected all 4 readings; its attempted `DELETE` failed with `attempt to write a readonly database`. On a temporary copy, I added a Windows deny-write ACL for the current user: `SELECT COUNT(*)` returned 4 and a `DELETE` failed with the same read-only database error. The original file ACL was restored before deleting the temporary copy. This confirms both connection-level and Windows file-level write rejection in this environment. Unlike `mode=ro`, an OS ACL applies to every process running under the denied identity; protect the database directory and related files as well when defining a real deployment boundary.

**ACL evidence limitation:** The saved summary does not include the original Windows ACL command or terminal transcript. A new check on a disposable copy on 30 November 2026 successfully applied a deny-write ACL with `icacls`, but under the current tool execution identity both an ordinary `SELECT` and `DELETE` then failed with `unable to open database file`. The copy's original ACL was restored and the copy removed. This attempt did not reproduce the earlier summary's successful `SELECT COUNT(*) = 4`; it is not a substitute for the original test. The `mode=ro` connection test is separately documented and did return four rows while rejecting `DELETE`.
