# PostgreSQL server comparison — manual exercise

This portfolio does not contain server credentials, and no course PostgreSQL server was accessed during implementation. Replace the placeholders below only with details supplied through the course LMS/instructor; never commit a password or secret.

## Status and purpose

No personal participation or PostgreSQL observations are recorded here. The exercise is designed to compare a local embedded database with a server reached by multiple clients: query access, concurrent writers/transaction coordination, and what clients experience when the server becomes unavailable. The items below are expected learning points, not results observed by this student. This shared guide can be reused by pod mates, who should record their own actual participation separately.

## Connection details (student fills in locally)

- Host: `[INSTRUCTOR PROVIDED HOST]`
- Port: `[INSTRUCTOR PROVIDED PORT; often 5432, but verify]`
- Database: `[INSTRUCTOR PROVIDED DATABASE]`
- Username/role: `[INSTRUCTOR PROVIDED ROLE]`
- Password: enter through the approved browser UI or a local secret prompt; do not paste it into this file or Git.
- Client: course browser UI or `psql`; record client/version: `[STUDENT INPUT REQUIRED]`.

For a local `psql` client, use placeholders and let `psql` prompt for the password:

```powershell
psql "host=<HOST> port=<PORT> dbname=<DATABASE> user=<ROLE> sslmode=require"
```

Use the actual SSL mode and connection instructions given by the instructor. Do not substitute a guessed endpoint.

## Comparable SQL

Run in the assigned database/role:

```sql
CREATE TABLE module6_device (
    device_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    vendor TEXT NOT NULL,
    firmware TEXT NOT NULL
);

INSERT INTO module6_device(device_id, name, vendor, firmware) VALUES
  (1, 'cnc-01', 'Siemens', '4.2'),
  (2, 'cnc-02', 'Fanuc', '3.9'),
  (3, 'molder-07', 'Arburg', '8.1');

SELECT vendor, COUNT(*) AS devices
FROM module6_device
GROUP BY vendor
ORDER BY vendor;
```

Record the actual query output and elapsed time here: `[STUDENT INPUT REQUIRED: actual server query result and context]`.

## Two-writer observation

Open two independent connections using the assigned role. In Session A:

```sql
BEGIN;
UPDATE module6_device SET firmware = '4.3' WHERE device_id = 1;
SELECT pg_sleep(10);
COMMIT;
```

During the ten-second pause, run in Session B:

```sql
BEGIN;
UPDATE module6_device SET firmware = '4.4' WHERE device_id = 1;
COMMIT;
```

Record which statement waited, the final row value, and the client behavior. Use a disposable row/table if instructed; clean up only your own objects according to course directions. Do not claim any result until this has actually been run.

## Observation record — fill only after the actual exercise

| Activity | Date/client/database context (no credentials) | Actual query or operation/output | What became easier? | What became harder or failed? |
|---|---|---|---|---|
| Query output | STUDENT INPUT REQUIRED | STUDENT INPUT REQUIRED | STUDENT INPUT REQUIRED | STUDENT INPUT REQUIRED |
| Two independent writers | STUDENT INPUT REQUIRED | STUDENT INPUT REQUIRED (which statement waited/committed and final value) | STUDENT INPUT REQUIRED | STUDENT INPUT REQUIRED |
| Instructor server-stop demonstration | STUDENT INPUT REQUIRED | STUDENT INPUT REQUIRED (what clients actually showed) | STUDENT INPUT REQUIRED | STUDENT INPUT REQUIRED |

Do not fill a row from expected behavior or theory. If the exercise was not attended, leave it unfilled and say no personal observation was recorded.

## Operational considerations

A client/server connection requires a reachable host and port, a database name, an authenticated role, and a network route (often TLS). DNS, routing, firewall, credentials, server availability, connection limits, and network partitions add failure modes absent from a single local SQLite file. A server can coordinate multiple clients and concurrent transactions, but a client cannot complete a request while the server or network is unavailable. The actual failure behavior, retry policy, and recovery procedure depend on the deployed PostgreSQL service and must be observed or documented for that service.
