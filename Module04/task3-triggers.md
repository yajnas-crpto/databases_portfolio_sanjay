**Exercising the Triggers:**
```text
sqlite> INSERT INTO reading(sensor_id, ts, value, interval_s) VALUES (2,'2026-03-01 09:00:00', 2.7, 1);
sqlite> UPDATE reading SET value = 1.4 WHERE sensor_id = 2;
```

**1. Alarm Row Produced (via AFTER INSERT trigger):**
```
sqlite> SELECT * FROM alarm;
1|2|2026-03-01 09:00:00|2.7|vibration over 2.0 mm/s
```

**2. Audit Row Produced (via AFTER UPDATE trigger):**
```
sqlite> SELECT * FROM audit;
1|1|2.7|1.4|2026-11-07 15:07:00
```

Trigger Cost Note:
Triggers run synchronously as part of the transaction. An AFTER INSERT alarm trigger evaluates its condition for each inserted row and creates an alarm row when the condition matches. The benchmark below measures that cost for this database and workload; the size of the slowdown should be based on those measurements rather than assumed in advance.
# Task 3: Trigger Cost Measurement

Run the reproducible benchmark with:

```powershell
.venv\Scripts\python.exe Module04\trigger_benchmark.py --rows 10000 --runs 5
```

The script makes a fresh temporary SQLite backup for every sample, inserts the same 10,000 deterministic `vib_rms` rows in one transaction, and measures `executemany` plus commit. The trigger-on case keeps `trg_vib_alarm`; the trigger-off case drops only that trigger from its temporary copy. Each run checked 10,000 inserted readings, database integrity, and the expected alarm count (1,000 with the trigger, 0 without it). The original `edge.db` and persistent benchmark outputs are not modified.

Environment: Python 3.14.8, SQLite 3.53.1, Windows 11. Raw seconds, in run order:

| Case | Five measured seconds | Median | Alarm rows per run |
|---|---|---:|---:|
| Alarm trigger on | 0.062764, 0.059451, 0.056275, 0.051617, 0.048212 | 0.056275 | 1,000 |
| Alarm trigger off | 0.039716, 0.031644, 0.040651, 0.034067, 0.030017 | 0.034067 | 0 |

In this run, trigger-on ingestion had a 1.65x median elapsed time (about 65% more) and generated 1,000 alarm rows. The result is machine- and workload-specific; timings trended down across samples, so cache/warm-up and filesystem effects are visible. The evidence supports the trigger's extra work, but not a universal slowdown factor. Re-run on the target device and workload before using this ratio for capacity planning.
