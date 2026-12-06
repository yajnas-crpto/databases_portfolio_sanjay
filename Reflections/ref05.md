# Reflection 5 in Module 5

### Key Take-Away & Advice

- **Key Take-Away:** I learned why database normalization is important and how 1NF, 2NF, and 3NF help reduce duplicate data and prevent update, insert, and delete anomalies. I also learned that denormalization can improve read performance, but it can create extra costs for updates and storage.
- **Advice:** Understand why tables are split during normalization instead of just memorising the different normal forms. It is also important to consider how a database will actually be used before deciding whether to normalize or denormalize it.

### What Was Good?

- I found creating `normalize.db` and generating approximately 200,000 rows in a flat table interesting. It was useful to work with a larger dataset and see how the information could be organised into smaller related tables.
- Comparing normalized and denormalized designs helped me understand that database design involves trade-offs rather than one solution that is always best.

### What Was Difficult & Where Did I Struggle?

- Understanding functional dependencies and deciding which attributes belong in separate tables required some thought.
- Comparing the two designs was also challenging because performance depends on the type of queries and operations being performed. This helped me understand why the best design can differ depending on the workload.

### Peer Interaction & Teamwork

- Our team decided to work remotely together during the lecture and informed the professor about our arrangement. We worked through Module 5 together and shared our understanding whenever someone needed help.
- Htet officially joined our pod during Module 5, after having worked with us on some tasks in Module 4. We welcomed him and helped him become familiar with the work we had already completed.
- Isa also joined our group later in Module 5. Having both of them involved gave us more opportunities to share knowledge and discuss different approaches. Our pod grew to six members.

### Help & Extra Work

- **Help received:** Discussing the normalization and denormalization tasks with the group helped me understand the different design choices and their trade-offs.
- **Help given:** We supported the new members as they joined the pod and helped each other understand the module tasks.
- **Contributions:** I worked on creating the flat dataset, organizing the data into related tables, and comparing the normalized and denormalized approaches.

### Engineering Decision Log

| Decision | Alternatives considered | Evidence / reason |
|---|---|---|
| Keep the transactional source in 3NF (`machine`, `part`, `job`, `job_part`) | Run everything on the flat / reporting table | A site change touched 1 row in 3NF versus 4,000 rows in `report_jobpart` (median 0.998 ms vs 8.028 ms). The reporting design used about 72.6% more storage (8,155,136 vs 14,077,952 bytes). |
| Add a reporting snapshot only if dashboard latency justifies it | No reporting table at all | The reporting query was faster (median 98.508 ms vs 124.415 ms, same 350 rows), but the gain is modest, so it has to be weighed against storage and refresh cost. See [`memo.md`](../Module05/memo.md). |
| Do not rely on `ix_report_machine` for the full aggregation | Keep the index by default | The median was 98.508 ms with the index and 89.405 ms without it, so the index did not help this query. |
| Refresh the snapshot in one transaction about every 30 s, and keep the old snapshot if validation fails | Update the report rows in place | Readers never see a half-replaced report, and a failed refresh leaves the last good copy in service. |

### AI Verification and Self-Assessment

- **Verification question:** *Do both designs return the same answer before I compare their speed?* `benchmark.py` checks that both dashboard queries return the same 350 rows, that `PRAGMA foreign_key_check` returns 0 rows and that `PRAGMA integrity_check` returns `ok` before any timing counts.
- **AI verification:** The saved Module 5 work does not identify a specific AI-generated suggestion or a check against the schema or benchmark, so I cannot describe a particular AI verification event. The technical conclusions in this reflection are supported by the documented dependency analysis, queries, plans, and measured results.
- **Self-assessment:** I can identify `(job_id, part_no)` as the candidate key for the job-part relation and explain how the partial and transitive dependencies motivate the normalized design. The benchmark helped me compare its repeated dashboard reads and single-row updates with the reporting table's query speed, larger storage use, and wider update. I understand why the reporting table can help a read-heavy workload while adding maintenance cost. I would like more practice deciding when that trade-off is worthwhile for a real workload.
