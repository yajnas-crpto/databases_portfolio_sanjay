# PostgreSQL server comparison

In the studio session I connected to the course PostgreSQL server through pgweb (pod database `pod09`, shared table `machine`) and ran the two-writer statement `UPDATE machine SET parts_produced = parts_produced + 1 WHERE machine_id = 1;`. When the database was stopped, the query failed with `dial tcp 127.0.0.1:5432: connect: connection refused`, although pgweb itself was still running ([screenshot](./pictures/pgweb-server-stopped.png)). I measured the embedded side of the comparison locally (two writers on one SQLite file, see [`concurrency-results.md`](./concurrency-results.md)). Where the server column below goes beyond what I saw in the session, it describes documented PostgreSQL behaviour. No credentials are stored in this repository.

## Same table on both engines

The device table from the JSON experiment, written so that it runs on SQLite and PostgreSQL:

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

## Embedded SQLite vs. PostgreSQL server

| Situation | SQLite (measured locally) | PostgreSQL server (documented behaviour) |
|---|---|---|
| Two writers at the same time | Only one writer at a time. Without a busy timeout the second writer fails with `database is locked`; with a 5 s timeout it waited about 0.5 s and then committed. | Row-level locking: two writers on different rows proceed in parallel, and a writer on the same row waits until the first transaction commits or rolls back. |
| Readers while someone writes | In WAL mode the reader was not blocked and saw the last committed data. | MVCC: readers are not blocked by writers and see a consistent snapshot. |
| Access from several machines | One file on one machine; sharing it over a network drive is not safe for many writers. | Many clients connect over the network, each with its own role and permissions (`GRANT`). |
| Failure modes | No network, credentials or service to fail; the risk is the local disk and file permissions. | **Observed:** when the database was stopped, my query failed with `connection refused` while the pgweb client kept running, so every client lost access at once. Connection limits, DNS, firewall and expired credentials are further failure points. |
| Operations | Nothing to install or run; backup is copying a file. | A service to install, update, monitor and back up. |

## Conclusion

For MachineX (one writer on the maintenance office PC, offline shop-floor network) SQLite is enough, and a server would only add failure modes. PostgreSQL becomes the better choice when several machines need to write to the same data at the same time or when users need individual access rights.
