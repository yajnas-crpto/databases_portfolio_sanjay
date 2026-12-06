# Module 6b shared technical observations

This guide describes the saved local experiments and general database concepts. Results are workload-, backend-, version-, and machine-specific. It does not imply that every pod member personally ran the experiments.

## SQLite JSON

The recorded SQLite 3.53.1 run created a `STRICT` device table with `meta TEXT NOT NULL CHECK(json_valid(meta))`. The check rejected malformed JSON. The experiment used `json_extract` for vendor data, `->>` for firmware, and `json_each` to expand an object's keys. For the vendor predicate, the saved plan used `SEARCH ... USING INDEX` with the indexed `json_extract(meta,'$.vendor')` expression; the equivalent `meta ->> '$.vendor'` predicate scanned the table. Expression indexes support the expression used to define them; equivalent-looking syntax is not guaranteed to match the index.

This pattern accommodates varying metadata fields while retaining valid-JSON enforcement. It does not provide the same field-level types and relational constraints as dedicated columns; frequently queried paths need deliberate validation and indexing.

## `shelve` and SQLite

Five recorded runs used 50,000 session keys and values on Python 3.14.8 / Windows 11, with `shelve` backed by `dbm.sqlite3`:

| Operation | Median [min, max], seconds |
|---|---:|
| Shelve set | 39.703973 [38.768325, 40.264360] |
| Shelve get | 0.687842 [0.652725, 0.798656] |
| SQLite set | 0.217630 [0.201887, 0.249258] |
| SQLite get | 3.686192 [3.580235, 3.809576] |

Median storage was 4,083,712 bytes for shelve and 3,489,792 bytes for SQLite. SQLite grouped sessions by `filter_city` in a cross-session SQL query. Shelve reads were faster in this setup, while SQLite writes were faster; however, SQLite used one transaction for its insert loop while shelf assignments were individual. The timings are not a perfectly symmetric write comparison and should not be generalized to another dbm backend or transaction configuration.

An exact-key store is simple when the application gets and sets whole values by key. SQLite adds transactions, constraints, and declarative filtering/grouping across records. The choice depends on the access pattern and consistency needs, not one timing alone.

## ACID, BASE, CAP, and server trade-offs

- **ACID** describes transaction properties: all-or-nothing changes, preserved constraints, controlled concurrent effects, and committed data durability under the configured failure model.
- **BASE** is a descriptive vocabulary often associated with distributed services and eventual consistency. A delayed analytical snapshot is one example of stale derived data, which needs timestamps, validation, and an agreed freshness limit.
- **CAP** concerns distributed systems during a network partition: a system cannot guarantee both linearizable consistency and a response to every request on all sides of the partition. It is not a blanket rule that every database permanently chooses two of three, and an embedded local database is not a distributed replica system.
- **Embedded engines** avoid a network hop and separate server operations but place file access and application responsibilities on the local host. **Client/server engines** can coordinate multiple clients and centralize roles, but add network, authentication, service availability, and administration dependencies.

On the course PostgreSQL server (pgweb, `pod09`) I ran the two-writer `UPDATE`; when the database was stopped, the query failed with `connection refused` while pgweb kept running. The two-writer behaviour of SQLite was measured locally ([`concurrency-results.md`](./concurrency-results.md)), and the full comparison is in [`server_comparison.md`](./server_comparison.md).

## Summary for the pod

The JSON, key-value and theory exercises show that database choice depends on the workload. From the saved results: SQLite when session writes and relational queries matter, and `shelve` when exact-key reads dominate. The JSON experiment also shows why validation and exact expression matching for indexes matter.
