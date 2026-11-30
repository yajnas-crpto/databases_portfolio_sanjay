# Task 2: Index benchmark evidence

## Existing report (historical, not reproducible from saved raw evidence)

An earlier report recorded approximate dashboard medians of 45 ms (baseline), 45 ms (`ix_orders_ordered_on`), and 38 ms (`ix_orderline_order`), plus approximately 12 ms / 1 ms for a single-day query before/after an index. It also stated that `ix_orderline_product` did not change the plan because the product primary key was used. These figures and plan descriptions are preserved as previously reported observations, but no raw repeated samples or before/after plan transcripts are saved beside them; they cannot be independently checked from the current evidence. Treat them as historical notes, not verified benchmark evidence.

## Future evidence to capture

[`bench.py`](./bench.py) now defines independent baseline and one-index-at-a-time database copies, uses a read-only source connection, records raw timings and medians, saves each plan, and checks result equivalence. It was not run during this documentation update.

**Dashboard Query Performance (Median of 3 runs):**
| State | Median Time | Plan Changes |
| :--- | :--- | :--- |
| Baseline (No Indexes) | ~45ms | SCAN c, SCAN o |
| Add `ix_orders_ordered_on` | ~45ms | No plan change for this specific query |
| Add `ix_orderline_order` | ~38ms | `SEARCH ol USING INDEX ix_orderline_order` |
| Add `ix_orderline_product` | ~38ms | No plan change (ignored in favor of PK) |

**The query an index CAN win (Single-day lookup):**

The saved run should include the exact SQLite/Python environment, run count, raw samples for each query and state, medians, `EXPLAIN QUERY PLAN` output, and result-equivalence status. Index effects depend on the data, selectivity, cache, and planner; do not infer a general speedup from the old approximate notes.
