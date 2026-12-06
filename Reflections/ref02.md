# Reflection 2 in Module 2

### Key Take-Away & Advice

- **Key Take-Away:** I learned about entities, attributes, and relationships, and how these three work together when designing a database. I also learned how primary keys, foreign keys, and other keys help maintain the structure and connections between tables.
- **Advice:** Take time to understand ER diagrams and the role of each part. They make it easier to see how information is organised and how different tables are connected.

### What Was Good?

- I found creating and understanding ER diagrams interesting. I especially liked how Mermaid can turn text into diagrams, making the database structure easier to understand.
- Learning about keys and relationships also helped me understand how a database design can represent real-world information.

### What Was Difficult & Where Did I Struggle?

- It was difficult to keep up with Module 2 because I was unable to attend the class due to personal reasons. However, my teammates shared the relevant information with me, which helped me understand the topics and continue with the tasks.
- I also came across errors while completing the work. Using AI helped me understand what was causing them and how to fix them, although I still needed to check that the solutions worked.

### Peer Interaction & Teamwork

- We stayed in contact within our Task Pod and shared information when someone needed help. Since I had missed the class, my teammates helped me catch up with the material.
- I also had the opportunity to help Sebastian with some of the module's concepts and practical issues, including understanding constraints and working through a Git push problem.

### Help & Extra Work

- **Help received:** My teammates shared the information I had missed during the class and helped me understand the work.
- **Help given:** I supported Sebastian with questions about constraints and a Git push issue. We also helped each other whenever someone encountered a problem.
- **Contributions:** I completed the individual tasks, worked on the ER diagrams, and used AI to help troubleshoot errors while checking the results myself.

### Engineering Decision Log

| Decision | Alternatives considered | Evidence / reason |
|---|---|---|
| Replace the comma-separated `parts_used` column with a `job_part` junction table | Keep the list and split it in application code | The list breaks 1NF: job 1 stores `P-1001,P-1002`, and a normal `JOIN` to `part` cannot match it. See [`study-log.md`](../Module02/study-log.md) and [`er-audit.md`](../Module02/er-audit.md). |
| Machine subtypes: one table with a `machine_type` discriminator and a table-level `CHECK` | Base table plus `cnc_mill` / `injection_molder` subtype tables | Only two disjoint subtypes with one specific attribute each. The single-table `CHECK` enforces exactly one subtype per row without joins; the subtype tables would need a trigger to stop a machine from appearing in both. |
| `serial_no` prefix rule (`SN-`) in the Pydantic model; `UNIQUE` and foreign keys in the database | Put every rule only in the application, or only in the database | Formatting rules give the user an immediate, readable error in the app. Structural rules must hold even if someone writes to the database directly. See [`contract.py`](../Module02/contract.py). |

### AI Verification

- **Verification question:** *Can I reproduce the AI's claim with our own data in `legacy.db`?*
- **1NF answer:** the LLM said a comma-separated list is not atomic and should become a junction table. I checked it against `legacy.db`: job 1 holds `P-1001,P-1002`, and joining that column to `part` returns no match.
- **Orphan-row examples:** the LLM gave general examples of missing foreign keys. I only accepted the point after finding the same defect in our data: a maintenance job references `cnc-05`, which does not exist in the machine table.
- **Errors I fixed with AI help:** I used the explanations to understand error messages, then re-ran the SQL and the `COUNT` queries in [`er-audit.md`](../Module02/er-audit.md) to confirm the fix instead of trusting the explanation.
