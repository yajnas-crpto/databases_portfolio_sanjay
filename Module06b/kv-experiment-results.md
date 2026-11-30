# Key-value versus SQLite session experiment

## Method

Each default run creates **50,000** deterministic session keys and string values. Both stores perform one set per key and one get per key in the same order; SQLite wraps its individual insert statements in one transaction. Five independent runs are summarized using median, minimum, and maximum. The script validates every returned value, reports temporary storage sizes, records Python/platform/dbm backend, and runs a relational `GROUP BY filter_city` in SQLite. Temporary session files are removed after each run; only CSV and JSON evidence remains.

## Four primary measurements

The actual current-machine results are saved in [`results/kv-results.csv`](./results/kv-results.csv) and [`results/kv-results.json`](./results/kv-results.json). On Python 3.14.8 / Windows 11, the observed shelve backend was `dbm.sqlite3`. The four primary measurements (median [min, max], in seconds) were:

1. `shelve_write_set_s` — **39.703973 s** [38.768325, 40.264360] for 50,000 individual shelf assignments.
2. `shelve_read_get_s` — **0.687842 s** [0.652725, 0.798656] for 50,000 individual lookups with value validation.
3. `sqlite_write_set_s` — **0.217630 s** [0.201887, 0.249258] for 50,000 individual parameterized inserts plus one transaction commit.
4. `sqlite_read_get_s` — **3.686192 s** [3.580235, 3.809576] for 50,000 primary-key queries with value validation.

The combined per-run medians were **40.371038 s for shelve** and **3.904583 s for SQLite**. Median temporary storage was **4,083,712 bytes for shelve** and **3,489,792 bytes for SQLite**. The timing asymmetry is real for this setup: shelf reads were faster, SQLite writes were much faster, and the SQLite write loop used one explicit transaction while shelf exposed individual key assignments. Do not generalize these timings: `shelve` uses the Python platform’s dbm backend, and backend implementation, filesystem, cache, Python build, and transaction settings change results. SQLite’s relational query is explicit: it groups sessions by city filter in SQL; a basic shelf lookup API would have to enumerate and parse values in application code.

## Personal choice

[STUDENT INPUT REQUIRED: Which would you ship for the dashboard session workload, and which observed measurement or capability decides it?]

## Suggested choice for review

For a session workload that mixes writes with cross-session filtering/grouping, SQLite is the stronger suggestion from this experiment: its recorded set median was 0.217630 s versus shelve's 39.703973 s, it supports the demonstrated `GROUP BY filter_city`, and its median storage was smaller in this run. For a workload dominated by exact-key reads with little relational querying, shelve is worth considering: its recorded get median was 0.687842 s versus SQLite's 3.686192 s.

Treat this as a proposed interpretation for each student to review and adopt or change. The write comparison is asymmetric because SQLite used one transaction while shelf performed individual assignments; the backend was `dbm.sqlite3` on Windows, so a different platform can behave differently. Consider transaction guarantees, concurrency, query needs, backend support, and actual read/write mix before choosing.
