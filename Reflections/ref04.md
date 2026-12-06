# Reflection 4 in Module 4

### Key Take-Away & Advice

- **Key Take-Away:** I learned that edge databases must enforce their own data rules instead of relying only on application code. I want to remember the three layers of integrity: Entity, Referential, and Semantic.
- **Advice:** Do not rely only on application code to prevent bad data. Use database features such as `CHECK` constraints, foreign keys, and `STRICT` tables to help keep the data valid.

### What Was Good?

- I enjoyed testing constraints and seeing SQLite reject invalid temperatures and incorrect data types. It helped me understand why database-level validation is important.
- Setting up the Python `UPSERT` script was also interesting because it handled duplicate network packets without creating duplicate records.
- Exploring triggers also helped me understand how a database can automatically react to changes in its data.

### What Was Difficult & Where Did I Struggle?

- I initially struggled to understand access control without a database server. Learning how SQLite uses read-only connections with `mode=ro` and file permissions instead of traditional database user roles was new to me.
- I also learned that foreign-key enforcement needs to be enabled for each connection. This caused some confusion when testing the tasks in a new terminal session.

### Interesting Exploration

- Exploring `BEFORE` and `AFTER` triggers was interesting. I learned that an `AFTER` trigger is useful for alarms because it only logs an alarm after the sensor reading has been successfully saved.
- Testing the different integrity rules also showed me how important it is to check invalid data rather than only testing whether valid data can be inserted.

### Peer Interaction & Teamwork

- During the initial Pod Study tasks (Tasks A and B), we worked together to test the unconstrained table and understand the three layers of integrity.
- We also worked with Htet on some of the Module 4 tasks, although he had not officially joined our pod at that point.
- I helped Sebastian debug an issue with `PRAGMA foreign_keys`. It had been reset to `OFF` in a new terminal connection, so we enabled it again, removed an incorrectly inserted row, and reran the test.
- After discussing the concepts and testing together, we continued with our individual edge database tasks.

### Help & Extra Work

- **Help received:** Working through the tasks with my teammates helped me understand the integrity rules and debug issues, especially when testing foreign-key enforcement.
- **Help given:** I helped Sebastian identify and fix the foreign-key setting issue in his new connection.
- **Contributions:** I completed the individual edge database tasks, tested constraints and triggers, and worked through the Python `UPSERT` and read-only access examples.

### Engineering Decision Log

| Decision | Alternatives considered | Evidence / reason |
|---|---|---|
| Alarm trigger as `AFTER INSERT` | `BEFORE INSERT` | A rejected reading leaves no alarm either way, because the statement is rolled back (shown in [`task4-and-5.md`](../Module04/task4-and-5.md)). The difference is replay: with `ON CONFLICT ... DO UPDATE`, a `BEFORE INSERT` trigger still fires for a reading that is already stored and turns into an update, so a replay would create a second alarm. `AFTER INSERT` only fires when a new row is really inserted. |
| Keep the alarm trigger in the database | Check the threshold in the Python ingest script | With 10,000 rows (5 runs) the median was 0.056 s with the trigger and 0.034 s without it (about 1.65x), and it produced the expected 1,000 alarms. That cost is small for this edge workload, and the rule still holds if another program writes to the database. See [`task3-triggers.md`](../Module04/task3-triggers.md). |
| `INSERT ... ON CONFLICT(sensor_id, ts) DO UPDATE` for ingestion | Plain `INSERT` (duplicates) or `INSERT OR IGNORE` | A replay kept 4 readings and 1 alarm, so the data is idempotent. However, the audit table grew from 1 to 7 rows because each replay counts as an update. Next time I would add `WHERE excluded.value IS NOT reading.value` to the upsert so unchanged rows do not create audit noise. See [`task2-ingest.md`](../Module04/task2-ingest.md). |
| Read-only access through `mode=ro` and file permissions | Server roles and `GRANT` | There is no server on the edge device. This is fine for one machine with one owner, but not for a multi-tenant web app that needs per-user rights. |

### AI Verification and Self-Assessment

- **Verification question:** *What result would prove the claim wrong?* For "UPSERT makes ingestion idempotent" I replayed the CSV twice on a copy of `edge.db`. The reading count stayed at 4, but the audit table grew from 1 to 7, so the precise claim is "idempotent for the readings, not side-effect-free while the audit trigger is enabled".
- **AI verification:** The saved Module 4 materials do not identify a particular AI-generated suggestion or prompt, so I cannot name a specific suggestion that I checked. The documented conclusions are supported by the saved SQL, script behavior, query outputs, and benchmark results.
- **Self-assessment:** The constraint and ingestion evidence shows that I can explain why `CHECK`, `STRICT`, keys, and foreign keys protect different rules, and why `UPSERT` prevents duplicate reading contents on replay. The trigger outputs helped me understand the alarm and audit side effects, while the timing comparison showed that trigger work has a measurable cost for this workload. I can explain connection-level read-only access and the difference between that and server roles. The exact Windows ACL transcript was not recoverable in the current environment, so I would need to repeat that part in the intended environment before claiming its command-level proof.
