# Reflection 7 — Final Project: MachineX

**Team repository:** [Databases-Final-Project-Repository](https://github.com/Emannual20/Databases-Final-Project-Repository/tree/main) (project folder `MachineX-schema/`)
**Project ticket:** [Module06b/project-ticket.md](../Module06b/project-ticket.md)

### My Role and Contribution

- **Role:** schema architect and Pod A lead, see the team's [`docs/team.md`](https://github.com/Emannual20/Databases-Final-Project-Repository/blob/main/MachineX-schema/docs/team.md).
- **Schema:** `schema.sql`, its tests and the schema documentation. My version 2 had 10 tables and 55 tests. The final version 3 has 17 tables and 82 schema tests.
- **Integration:** I brought the work from the different branches together and merged it into `main` ([#5](https://github.com/Emannual20/Databases-Final-Project-Repository/pull/5), [#6](https://github.com/Emannual20/Databases-Final-Project-Repository/pull/6)).
- **Fair:** I presented the technical part on 17 December: the schema, the team roles and the evidence.

### Key Take-Away & Advice

- **Key Take-Away:** AI helped me a lot to build a good schema, but I could not take everything it gave me at face value. I am the one who has to know that the schema is right and works for the project.
- **Advice:** Test the design early, before the real data goes in. It is easier to fix a mistake when the tables are still empty.

### What Was Good?

- The schema worked for the whole team. The others built their queries, triggers and interface on top of it.
- I am also happy with the presentation. The technical part was large and I had to cover work from everyone, but I could explain it and still keep the main idea clear.
- We stuck to one story, Tom Brown and his morning list, and I think this made our project easy to follow.

### What Was Difficult & Where Did I Struggle?

- **Designing the tables and keys:** I first built the database for only one machine. That was too small for the project, so I had to change the design to work for 100 machines.
- **Merging the branches:** everyone had worked separately, so I had to check what worked and what belonged in `main`.
- **Preparing for the fair:** there was much to cover in a few minutes. Deciding what to say and what to leave out was hard, also because I did not know every part made by the others in depth.

### Peer Interaction & Teamwork

- Sebastian gave me the idea to make the scope bigger than one machine, and Rayan supported this too.
- I had started the database without a story. Rayan and Sebastian helped me with that, so the design became part of a real case instead of just some random tables.
- At the fair I was asked why we used indexes, why the schema is designed like this and how the tables are connected, what the AI log is for, and which AI mistake I had to fix. I was able to answer these questions.

### Engineering Decision Log

| Decision | Alternatives considered | Evidence / reason |
|---|---|---|
| 100 machines in five plants | One machine, as in my first design | One machine has only 8,761 readings, too few for a useful index test. All 100 give 876,100. |
| Foreign keys that also carry `machine_id`, for example from `work_order` to `alert` | Simple foreign keys on the id alone | The database makes sure that an alert and its work order belong to the same machine. |
| `ON DELETE RESTRICT` on the foreign keys | `ON DELETE CASCADE` | Deleting a machine must not silently delete its history. |
| `CHECK` for allowed status values, a trigger for allowed status changes | Only `CHECK` | A `CHECK` sees only the new row, so it cannot stop a jump from `requested` to `closed`. Aron built the trigger for this. |
| One SQLite file | PostgreSQL server | One writer, and it has to work offline. This follows my [Module 6b decision record](../Module06b/decision-record.md). |

The full list is in the team's [`docs/schema.md`](https://github.com/Emannual20/Databases-Final-Project-Repository/blob/main/MachineX-schema/docs/schema.md).

### AI Verification

- **How I used AI:** I used Claude for the schema, the first ingestion pipeline, the merging of the branches and the documentation, and to help me write up this reflection from my own answers. The project work is recorded in the team's [`docs/ai-log.md`](https://github.com/Emannual20/Databases-Final-Project-Repository/blob/main/MachineX-schema/docs/ai-log.md).
- **What went wrong:** when I tested the queries before the data was loaded, I kept getting errors. While looking for the reason I found out that the foreign keys were not switched on. SQLite has them off by default, and I had not checked this.
- **How I fixed it:** `PRAGMA foreign_keys = ON` now runs on every connection that writes data. To check it, I tried to insert a reading for machine 999, which does not exist, and it was rejected ([screenshot](../Module07/pictures/machinex-foreign-key-rejected.png)).
