### Task 1: Reconstruct the ER model

#### 1. Entities, Attributes, and Intended Primary Keys
*   **Machine**
    *   **Attributes:** `machine_name`, `serial_no`, `site`, `installed`
    *   **Intended Primary Key:** `machine_name` (used as reference in jobs table)
*   **Part**
    *   **Attributes:** `part_no`, `description`, `unit_price`
    *   **Intended Primary Key:** `part_no`
*   **MaintenanceJob**
    *   **Attributes:** `job_id`, `machine_name`, `technician`, `done_on`, `parts_used`
    *   **Intended Primary Key:** `job_id`
*   **Technician** *(Hidden as a text column, but represents a distinct real-world entity)*
    *   **Attributes:** `name` 
    *   **Intended Primary Key:** `name`

#### 2. ER Diagram (Mermaid)
```mermaid
erDiagram
    MACHINE ||--o{ MAINTENANCE_JOB : "undergoes"
    TECHNICIAN ||--o{ MAINTENANCE_JOB : "performs"
    MAINTENANCE_JOB }o--o{ PART : "uses"

    MACHINE {
        string machine_name PK
        string serial_no
        string site
        string installed
    }
    PART {
        string part_no PK
        string description
        string unit_price
    }
    MAINTENANCE_JOB {
        int job_id PK
        string machine_name FK
        string technician FK
        string done_on
        string parts_used
    }
    TECHNICIAN {
        string name PK
    }
```
#### 3. Determine Cardinalities with Counts
**Sample evidence for the m:n (Many-to-Many) relationship between Jobs and Parts:**
```sql
SELECT job_id, parts_used,
       LENGTH(parts_used) - LENGTH(REPLACE(parts_used, ',', '')) + 1 AS n_parts
FROM maint_job;
```
The documented sample has two comma-separated parts in Job 1, and P-1001 appears in more than one job. This supports an m:n relationship in the sample. It is not a guarantee about every possible maintenance job in the domain.

Proving the 1:n (One-to-Many) relationship between Machines and Jobs:
SELECT machine_name, COUNT(*) as job_count 
FROM maint_job 
GROUP BY machine_name;

The documented sample shows cnc-01 with two jobs (Job 1 and Job 4). This is an observed sample count; the one-machine-per-job rule is a domain/model assumption, not established for all possible data by this count.

#### 4. Modeled vs. Hidden Cardinalities
1:n (One-to-Many): The intended model places a machine reference and technician value on each maintenance job, but the legacy schema declares no foreign keys. The sample's observed counts do not enforce a domain cardinality.

m:n (Many-to-Many): This is hidden inside a single comma-separated text string (parts_used), entirely violating First Normal Form (1NF) by failing to use a proper junction table.

1:1 (One-to-One): No one-to-one relationship is represented in the legacy schema.

**Conceptual entity versus legacy contract:** Technician is useful as a conceptual ER entity because people perform maintenance jobs. The legacy `maint_job.technician` column is only free text: there is no Technician table, key or foreign key. The corrected contract currently retains technician as text as well; a normalized Technician table would be a separate design change, not something the existing contract already guarantees.

### Task 2: Integrity Defects

The five defect queries were run read-only against `Module02/legacy.db` on 30 November 2026. Results matched the saved orphan, duplicate-key, and invalid-date rows; the text comparison and comma-list join are corrected below to match the actual output.

-- Defect 1: orphan maintenance jobs (machine_name not in machine)
SELECT m.job_id, m.machine_name
FROM maint_job m
LEFT JOIN machine x ON m.machine_name = x.machine_name
WHERE x.machine_name IS NULL;
Result: 3|cnc-05
Production Impact: An orphan job cannot be attributed to a valid machine, meaning maintenance costs and labor are lost or assigned to non-existent equipment.

-- Defect 2: duplicate natural keys in part
SELECT part_no, COUNT(*) AS copies
FROM part GROUP BY part_no HAVING COUNT(*) > 1;
Result: P-1003|2
Production Impact: Duplicate part numbers corrupt inventory tracking, potentially causing the purchasing department to double-order parts or report inaccurate stock levels.

-- Defect 3: unit_price stored as text — a numeric comparison fails silently
SELECT part_no, unit_price FROM part WHERE unit_price < '15';   -- 'text ordering', not money!
Read-only result (30 November 2026): `P-1001|12.50`. The column is `TEXT`, so this predicate compares text values rather than numeric prices. `'12.50' < '15'` is true lexicographically; `'48.00' < '15'` is false. The earlier saved output that included P-1002 was inconsistent with the predicate.
Production Impact: Text ordering does not implement numeric price comparison. For example, lexical ordering can disagree with numeric ordering (`'9.90'` sorts after `'15'` as text although 9.90 is numerically less than 15). Store prices as a numeric type and use a numeric parameter.

-- Defect 4: installed dates that are not dates
SELECT machine_name, installed FROM machine
WHERE installed NOT GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]';
Result: RANDOM-NAME|unknown
Production Impact: Storing non-date strings like 'unknown' in a date field will crash automated scheduling scripts and invalidate machine depreciation reporting.

-- Defect 5: the m:n list only "joins" when it holds exactly one part
SELECT j.job_id, p.description
FROM maint_job j
JOIN part p ON p.part_no = j.parts_used;   -- the list is not a key
-- Job 2 matches both duplicate P-1003 rows; job 3 matches P-1001 once.
-- Job 1's comma-separated value and Job 4's NULL do not match a part_no.
Read-only result (30 November 2026): `2|Coolant filter` twice, then `3|Ball bearing 6203`. The duplicate P-1003 part rows each join to Job 2. Job 1's comma-separated value and Job 4's `NULL` do not match any `part_no`.
Production Impact: A naive join on a comma-separated list silently drops jobs with multiple parts (like Job 1), making complex maintenance work completely invisible in cost and part-usage analysis.

### Task 3: Data Contract

**Emitted Corrected DDL:**
sql
CREATE TABLE machine (
machine_id INTEGER NOT NULL,
serial_no VARCHAR NOT NULL,
site VARCHAR NOT NULL,
installed DATE NOT NULL,
PRIMARY KEY (machine_id),
CONSTRAINT uq_machine_serial UNIQUE (serial_no)
) ;

CREATE TABLE part (
        part_no VARCHAR NOT NULL, 
        description VARCHAR NOT NULL, 
        unit_price NUMERIC(9, 2) NOT NULL, 
        PRIMARY KEY (part_no)
) ;

CREATE TABLE maint_job (
        job_id INTEGER NOT NULL, 
        machine_id INTEGER NOT NULL, 
        technician VARCHAR NOT NULL, 
        done_on DATE NOT NULL, 
        PRIMARY KEY (job_id), 
        FOREIGN KEY(machine_id) REFERENCES machine (machine_id)
) ;

CREATE TABLE job_part (
        job_id INTEGER NOT NULL, 
        part_no VARCHAR NOT NULL, 
        PRIMARY KEY (job_id, part_no), 
        FOREIGN KEY(job_id) REFERENCES maint_job (job_id), 
        FOREIGN KEY(part_no) REFERENCES part (part_no)
) ;

**Constraint Enforcement Decision:**
*   **Enforced in the Model (Pydantic):** The `serial_no` prefix check (ensuring it starts with "SN-"). *Why:* Formatting rules and business logic are best caught at the application layer, allowing the app to instantly show a helpful error message to the user before touching the database.
*   **Enforced in the Database (SQLAlchemy):** The `UNIQUE` constraint on `serial_no` and the `FOREIGN KEY` constraints. *Why:* Structural data integrity must be guaranteed at the lowest storage level. If someone bypasses the Python app and writes directly to the database, these constraints ensure the data cannot be corrupted.

### Task 4 (Stretcher): Model Inheritance

**Alternative 1: One table with a discriminator column (Single Table)**
```sql
CREATE TABLE machine_single (
    machine_id INTEGER PRIMARY KEY,
    serial_no TEXT NOT NULL UNIQUE,
    machine_type TEXT NOT NULL CHECK (machine_type IN ('CNC', 'Molder')),
    axes INTEGER,
    clamping_force_tons INTEGER,
    CHECK (
        (machine_type = 'CNC' AND axes IS NOT NULL AND clamping_force_tons IS NULL)
        OR
        (machine_type = 'Molder' AND axes IS NULL AND clamping_force_tons IS NOT NULL)
    )
) STRICT;
```

The table-level `CHECK` keeps each row in exactly one of the two subtypes and requires the corresponding subtype field.

**Alternative 2: Base machine table plus subtype tables (Class Table Inheritance)**

```sql
CREATE TABLE machine_base (
    machine_id INTEGER PRIMARY KEY,
    serial_no TEXT NOT NULL UNIQUE
) STRICT;

CREATE TABLE cnc_mill (
    machine_id INTEGER PRIMARY KEY REFERENCES machine_base(machine_id),
    axes INTEGER NOT NULL CHECK (axes > 0)
) STRICT;

CREATE TABLE injection_molder (
    machine_id INTEGER PRIMARY KEY REFERENCES machine_base(machine_id),
    clamping_force_tons INTEGER NOT NULL CHECK (clamping_force_tons > 0)
) STRICT;
```

The subtype tables avoid nullable subtype-specific columns and support subtype-specific attributes. A machine could still appear in both subtype tables; enforcing the disjointness rule would need a trigger or application-level rule.

**Decision:** For this small, disjoint set of two machine types, I would use the single table with a discriminator. Its `CHECK` enforces subtype membership in one row and avoids joins. If the subtypes gained many distinct attributes or more complex rules, I would reconsider separate subtype tables and explicitly enforce disjointness.
