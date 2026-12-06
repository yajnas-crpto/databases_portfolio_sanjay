# Reflection 3 in Module 3

### Key Take-Away & Advice

- **Key Take-Away:** I learned that AI-generated code can create a false sense of understanding. The important part is being able to test, verify, and explain the code yourself. I also learned how `EXPLAIN QUERY PLAN` helps us understand how SQLite executes queries and where performance improvements might be possible.
- **Advice:** Use AI as a tutor rather than an autopilot. Make sure you understand the query and its logic before submitting your work.

### What Was Good?

- I enjoyed working with the 240,000-row `warehouse.db` database and seeing how query plans changed during testing.
- Benchmarking indexes was interesting because I discovered that adding an index does not always improve performance. Sometimes SQLite can use the primary key or another approach more efficiently.
- I also reorganised my repository into separate evidence files, which made my portfolio easier to follow.

### What Was Difficult & Where Did I Struggle?

- My biggest difficulty was realising that I sometimes relied too much on AI and could not confidently explain all the generated database logic from scratch.
- There were no major technical blockers, but this module showed me that I need to spend more time understanding and verifying the queries instead of only focusing on getting them to work.

### Peer Interaction & Teamwork

- Our pod worked well by sharing different parts of the work and explaining our findings to each other. Isa temporarily joined our pod for the Module 3 group task because his own pod partner was unavailable. He helped us understand relational algebra and how it connects to SQL.
- Sebastian explained the difference between the written order of SQL clauses and the order in which they are evaluated. Myo also helped with query tuning and security.
- I contributed by explaining `SCAN`, `SEARCH`, and `COVERING` from `EXPLAIN QUERY PLAN`. We also documented our findings in `sql-notes.md` so Jomarie could catch up after being absent.

### Help & Extra Work

- **Help received:** Isa, Sebastian, and Myo shared useful explanations with the group, which helped me understand different parts of the module.
- **Help given:** I explained query plan terminology to my teammates and shared what I learned from testing the queries.
- **Extra contributions:** I organised my repository into evidence files such as `task1-profiling.md` and `bench.py`, and helped document our group findings.

### Engineering Decision Log

| Decision | Alternatives considered | Evidence / reason |
|---|---|---|
| Keep `ix_orders_ordered_on` for selective date lookups | No index on `orders.ordered_on` | For the single-day lookup the plan changed from `SCAN o` to `SEARCH o USING INDEX ix_orders_ordered_on`, and the median dropped from 2.598 ms to 0.167 ms (3 runs, 111 identical rows). |
| Do not rely on any of the three indexes for the city dashboard | Add all candidate indexes "to be safe" | The dashboard plan stayed `SCAN ol` with primary-key searches in every index state; medians stayed between 104.6 and 108.2 ms. Extra indexes would only add write and storage cost here. See [`benchmark-results.md`](../Module03/benchmark-results.md). |
| Always use bound parameters (`?`) | Escape quotes by hand in f-strings | The payload `' OR '1'='1` turned the f-string lookup into an always-true condition, while the bound version returned no rows. See [`injection-notes.md`](../Module03/injection-notes.md). |

### AI Verification

- **Verification question:** *Do the actual `EXPLAIN QUERY PLAN` output and a repeated measurement agree with what the LLM (or I) predicted?*
- **LLM query (Task 1):** the generated city-revenue query was correct. It returned 4 cities with 500 distinct customers each, used `COUNT(DISTINCT ...)` and a half-open 2025 date range. See [`task1-profiling.md`](../Module03/task1-profiling.md).
- **Where the prediction was wrong:** I predicted `SCAN customer, SCAN orders, SEARCH order_line, SEARCH product`. The real plan was `SCAN ol` followed by integer-primary-key searches on `orders`, `customer` and `product`.
- **Correcting my own notes:** an earlier version of my notes claimed a covering-index search on `order_line` and dashboard times of about 45/38 ms. A clean re-run with saved plans in [`benchmark-run.json`](../Module03/benchmark-run.json) did not confirm this, so I replaced those claims with the measured values.
- **Lesson:** a plan claim only counts when I have the plan output saved next to it.
