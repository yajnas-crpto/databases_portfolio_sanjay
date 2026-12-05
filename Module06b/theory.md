# Module 6b — practical database theory

## ACID

- **Atomicity:** a transaction commits all of its changes or none of them.
- **Consistency:** a committed transaction preserves constraints and application invariants; the DBMS cannot infer every business rule automatically.
- **Isolation:** concurrent transactions are controlled so their effects follow the engine’s isolation rules. The exact phenomena prevented depend on engine and isolation level.
- **Durability:** after a successful commit, changes survive the failures covered by the engine’s documented durability configuration. Filesystem, hardware, and configuration still matter.

SQLite provides ACID transactions for its local database. DuckDB also has transactions, but its workload and concurrency design differ; this portfolio does not use DuckDB as the row-by-row session or ingestion store. The experiments measure workload behavior, not a complete crash-durability certification.

## BASE

BASE is a descriptive design vocabulary often expanded as Basically Available, Soft state, and Eventual consistency. It contrasts with strict transactional goals in some distributed services, but it is not a single formal protocol and does not mean that correctness or integrity can be ignored. A stale analytical snapshot is one concrete, bounded form of delayed propagation: publish its timestamp, validate it, and decide whether the report may tolerate that age.

## CAP, consistency, availability, and partitions

- **Consistency** in CAP means a single-copy/linearizable view of completed operations, not every possible use of the word consistency.
- **Availability** means every request to a non-failing node receives a response, even if the response may not include the latest write.
- **Partition tolerance** means the system continues to operate despite messages being lost or delayed between parts of a distributed system.

CAP does **not** say a system freely chooses any two properties at all times. When a network partition occurs, a distributed service cannot guarantee both linearizable consistency and availability for every request across the partition; it must reject/block some requests or return a response that may be stale. Without a partition, that specific trade-off is not forced. SQLite and DuckDB embedded in one local process do not coordinate remote replicas, so CAP is not the right lens for their local engine comparison. PostgreSQL client/server introduces network reachability and server availability, but one PostgreSQL instance is not by itself a distributed CAP system.

In the common shorthand, **CP-oriented** behavior preserves the consistent view by refusing or delaying requests that cannot be coordinated during a partition; **AP-oriented** behavior keeps responding on reachable sides and may expose divergent or stale state until reconciliation. Those labels describe partition-time trade-offs for a distributed design, not a permanent guarantee that every CP system is unavailable or every AP system is inconsistent during normal operation.

## Embedded versus client/server

An embedded engine is linked into the application process and works on local files. This removes a network hop and a separately managed server, while placing file access and process-level responsibilities on the application host. A client/server database centralizes access for concurrent clients and server-side authorization, while adding network, credentials, service operations, and availability dependencies. The Module 6b server comparison remains a manual exercise until real course access and observations are available.

## Why SQLite and DuckDB are different choices

SQLite is a relational, row-oriented embedded engine suited to transactional updates, constraints, and indexed point lookups in this portfolio. DuckDB is an embedded analytical engine that reads columnar Parquet and can project only needed columns for large scans and aggregates. The Module 6a benchmark measures both over the same shifted data and includes a separate small-write/lookup boundary; conclusions must use this machine’s measurements and result checks.

## JSON in SQLite still has a schema

The `device.meta` column is flexible about vendor-specific attributes, but the database still enforces that the value is valid JSON. Queries use documented JSON paths, and the expression index covers a specific expression. This is a deliberate flexible schema with weaker field typing and less direct relational structure than first-class columns; it is not “schema-free.”

## When a key-value store fits

A key-value store fits when the application primarily gets and sets whole values by exact key. `shelve` demonstrates this simple interface with platform-dependent storage. SQL offers tables, constraints, grouping, joins, and declarative filtering across records. The session experiment demonstrates one cross-session aggregate SQLite can express directly, then compares the cost and storage of the chosen implementations rather than declaring a universal winner.

## Student interpretation

The experiments strengthened my understanding that a database should be chosen for its access pattern: the JSON experiment showed how SQLite can validate and query optional metadata, while the key-value comparison showed the trade-off between exact-key reads, writes, and relational querying. The Module 6a results also helped me distinguish analytical scans from transactional operations. I still want more practical experience with concurrent access and server-based databases, as recorded in [`Reflections/ref06b.md`](../Reflections/ref06b.md).

### General synthesis for review

The experiments illustrate separate design axes. SQLite's constraints and transaction model support reliable local operational records; DuckDB and Parquet support large analytical scans; SQLite JSON allows optional metadata while a validity check and expression indexes preserve selected guarantees; and a key-value API can simplify exact-key access while limiting relational queries. A client/server database adds central multi-client coordination and role management, alongside network and service-availability dependencies. These are technical learning points from the documented material, not claims about an unrecorded personal PostgreSQL observation.
