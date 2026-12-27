# Module 7 — Final Project: MachineX

- **Team repository:** [Databases-Final-Project-Repository](https://github.com/Emannual20/Databases-Final-Project-Repository/tree/main) (project folder `MachineX-schema/`)
- **My role:** schema architect and Pod A lead (`schema.sql`, its tests and the schema documentation)
- **Project ticket:** [Module06b/project-ticket.md](../Module06b/project-ticket.md)
- **ER diagram:** [docs/er-diagram.md](https://github.com/Emannual20/Databases-Final-Project-Repository/blob/main/MachineX-schema/docs/er-diagram.md) (final version with 17 tables)
- **Presented:** project fair, 17 December 2026 (technical part)
- **Reflection:** [Reflection 7](../Reflections/ref07.md)

## Screenshots

**Foreign key enforced:** with `PRAGMA foreign_keys = ON`, a telemetry row for the non-existent machine 999 is rejected with `FOREIGN KEY constraint failed`, while the row for machine 1 is accepted.

![Foreign key rejection in machinex.db](./pictures/machinex-foreign-key-rejected.png)

**Schema tests:** this screenshot is from version 2 of the schema. The 55 schema tests pass and `schema.sql` builds a fresh `machinex.db` with all tables.

![55 schema tests pass](./pictures/machinex-schema-tests-pass.png)

**Headline query in Datasette:** Q1 "Which machines need a technician first?" for 2015-03-31 06:00 ranks Machining Centre 3 in Gütersloh first (3 errors in 24 h, vibration +31.9 % against its 7-day baseline).

![Q1 morning risk list](./pictures/machinex-q1-morning-risk-list.png)
