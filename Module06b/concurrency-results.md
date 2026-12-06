# Module 6b — Task 1 (The Boundary): two writers on one SQLite file

On the course PostgreSQL server I ran the two-writer `UPDATE` through pgweb (see [`server_comparison.md`](./server_comparison.md)). Here I measured the embedded side of the boundary locally: what happens when two connections try to write to the **same SQLite file** at the same time.

- Script: [`concurrency_test.py`](./concurrency_test.py) (standard library only, temporary database)
- Raw output: [`results/concurrency-results.json`](./results/concurrency-results.json) (Python/SQLite versions and platform of the run are recorded in the file)

Reproduce from the repository root:

```powershell
.\.venv\Scripts\python.exe Module06b\concurrency_test.py
```

## Results

| # | Setup | What happened |
|---|---|---|
| 1 | Rollback journal (`journal_mode=delete`). Writer A holds `BEGIN IMMEDIATE`; writer B tries to write with `timeout=0` | B fails immediately with `sqlite3.OperationalError: database is locked` |
| 2 | Same, but B uses `timeout=5` (busy timeout) and A commits after 0.5 s | B waits about 530 ms and then commits successfully, no error |
| 3 | `journal_mode=wal`. A has an open write transaction; a reader and a second writer connect | The reader is **not** blocked and sees the last committed row count (3); the second writer is still refused with `database is locked`; after A commits the reader sees 4 rows |
| 4 | Final check | Every committed row is present (A: 3, B: 1) and `PRAGMA integrity_check` returns `ok` |

## Three boundary observations

1. **Easier with embedded SQLite:** there is nothing to run or connect to. Concurrency control is a file lock, and with WAL mode readers keep working while one process writes. For MachineX's single writer on the maintenance PC this is enough.
2. **Harder with embedded SQLite:** only one writer at a time. A second writer must either retry or wait with a busy timeout; with `timeout=0` it fails straight away. Many simultaneous writers (for example several shop-floor PCs writing to one file over a network share) would need a server.
3. **Failure mode an embedded database does not have:** a server can be stopped or become unreachable, and every client then loses access even though its own machine is fine. With SQLite the data lives in the same process as the application, so there is no network, credential or service outage, but there is also no central coordinator for many clients.

## What I take from it

Use `BEGIN IMMEDIATE` plus a busy timeout for writers and WAL mode so readers do not block. This keeps SQLite as the right choice for one local writer, and shows the point where PostgreSQL becomes the better fit: many concurrent writers on different machines.
