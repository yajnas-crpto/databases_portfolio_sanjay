# Reflection 6b — Polyglot Persistence and the Decision

### Key Take-Away & Advice

- **Key Take-Away:** I learned that different database technologies are designed for different purposes. SQLite can handle relational data and JSON, while a key-value store such as `shelve` is useful for simple key-based access. Comparing them helped me understand why database selection should depend on the application's requirements, query patterns and performance needs.
- **Advice:** Do not choose a database just because it is familiar or easy to use. Consider how the application stores, retrieves and queries information. It is also important to understand the trade-offs between embedded databases, key-value storage and server-based database systems.

### What Was Good?

- I found the SQLite JSON experiment interesting because it showed that semi-structured information can be stored and queried without moving everything into a separate database system.
- Testing `json_extract`, `json_each` and expression indexes helped me understand how SQLite can work with JSON data while still using SQL and query plans.
- Comparing `shelve` and SQLite using 50,000 sessions was useful because it showed that one approach can be faster for one operation but slower for another.
- Learning about ACID, BASE and CAP helped me understand some of the design considerations involved when choosing between embedded and server-based database systems.

### What Was Difficult & Where Did I Struggle?

- Understanding when to use relational storage, JSON or a key-value store required some thought because each approach has different advantages.
- The `shelve` and SQLite comparison was challenging to interpret because the results differed between writing and reading operations.
- Understanding ACID, BASE and CAP also required some effort because these concepts describe different aspects of database behaviour and should not be treated as interchangeable.
- I also learned that database selection involves more than performance. Query flexibility, transaction guarantees, concurrency and operational requirements must also be considered.

### Peer Interaction & Teamwork

- I completed the individual exercises independently and occasionally helped other members when they needed clarification or assistance.
- For tasks that required pod intervention or group discussion, we worked together, with everyone contributing their ideas and understanding.
- Sharing our observations helped us compare different database approaches and understand that the most suitable technology depends on the workload.
- We also supported one another when discussing the trade-offs involved in choosing database technologies.

### Help & Extra Work

- **Help received:** Discussing the database exercises with the group helped me understand the differences between relational databases, JSON storage and key-value approaches.
- **Help given:** I helped other members when they needed clarification and shared my understanding of the technical exercises.
- **Contributions:** I worked on the SQLite JSON experiment, inspected query plans, compared `shelve` and SQLite using 50,000 sessions, and considered how different database technologies could be selected for different workloads.

### Engineering Decision Log

| Decision | Alternatives considered | Evidence / reason |
|---|---|---|
| Vendor metadata as JSON in SQLite with `CHECK(json_valid(meta))` and an expression index | A separate document database, or a fixed column per optional field | Invalid JSON was rejected. `json_extract(meta, '$.vendor') = ?` used `SEARCH device USING INDEX ix_device_vendor`, while the `->>` shorthand on the same path fell back to `SCAN device`, because the index only matches the exact expression it was built on. See [`json-query-plans.txt`](../Module06b/results/json-query-plans.txt). |
| Session state in SQLite when writes and relational queries matter; `shelve` only for read-heavy exact-key access | Use one store for everything | With 50,000 keys: shelve set/get 39.70 s / 0.69 s, SQLite set/get 0.22 s / 3.69 s. SQLite can also answer the cross-session `GROUP BY` that `shelve` cannot. |
| One local writer per SQLite file, with a busy timeout and WAL mode | A PostgreSQL server for MachineX | Without a timeout the second writer failed with `database is locked`; with a 5 s timeout it waited about 0.5 s and succeeded, and in WAL mode readers were not blocked. One writer on the maintenance PC does not need a server. See [`concurrency-results.md`](../Module06b/concurrency-results.md). |
| If only one engine is allowed: SQLite | DuckDB only | SQLite keeps transactions, constraints and ingestion. Reports would be slower, but there is no second copy to refresh. |

### AI Assistance & Learning Assessment

- **Verification question:** *Am I comparing like with like?* The key-value test used the same 50,000 keys and validated every value read back, but SQLite wrote in one transaction while `shelve` used individual assignments, so I treat the write gap as specific to this setup. The `->>` vs `json_extract` plan difference was confirmed from the saved plan output, not from an explanation.
- **AI verification:** I used AI assistance to understand the database concepts and compare different storage approaches. I checked the suggestions against the actual experiment results, SQL queries and query plans instead of relying only on the generated explanations.
- **Self-assessment:** I can now explain the differences between relational databases, JSON storage and key-value storage, and I understand why database selection depends on the workload. I can also explain the basic ideas behind ACID, BASE and CAP. I would still like more practical experience with concurrent database access and server-based database systems.
