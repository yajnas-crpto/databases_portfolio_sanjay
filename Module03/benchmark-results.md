# Task 2: Index benchmark evidence

The existing `warehouse.db` was opened read-only and copied into a temporary database for each independent index state. The benchmark made three timed runs per query and state, compared complete query results across states, and saved raw samples and plans in [`benchmark-run.json`](./benchmark-run.json). Environment: Python 3.14.8, SQLite 3.53.1, Windows 11. The temporary database copies were removed after the run; `warehouse.db` was not changed.

## Dashboard query

| State | Three samples (ms) | Median (ms) | Plan/result summary |
|---|---|---:|---|
| Baseline | 106.774, 109.514, 107.167 | 107.167 | `SCAN ol`; PK searches for orders, customer, product; temporary B-trees for grouping, distinct count, ordering; 4 rows |
| `ix_orders_ordered_on` | 108.221, 108.206, 109.615 | 108.221 | Same plan as baseline; 4 matching rows |
| `ix_orderline_order` | 106.247, 104.900, 104.531 | 104.900 | Same plan as baseline; 4 matching rows |
| `ix_orderline_product` | 104.622, 103.109, 104.703 | 104.622 | Same plan as baseline; 4 matching rows |

The dashboard plan did not select any of these indexes in this run. With only three sequential samples per state and similar timings, the small median differences do not establish a performance advantage.

## Selective single-day lookup

| State | Three samples (ms) | Median (ms) | Plan/result summary |
|---|---|---:|---|
| Baseline | 3.560, 2.598, 2.304 | 2.598 | `SCAN o`; customer PK search; 111 rows |
| `ix_orders_ordered_on` | 0.529, 0.167, 0.153 | 0.167 | `SEARCH o USING INDEX ix_orders_ordered_on`; customer PK search; 111 matching rows |
| `ix_orderline_order` | 3.693, 2.268, 2.355 | 2.355 | Same scan plan as baseline; 111 matching rows |
| `ix_orderline_product` | 3.704, 2.289, 2.386 | 2.386 | Same scan plan as baseline; 111 matching rows |

The date index changed the plan for this selective equality lookup. Its recorded median was lower in this three-run sample; the plan change is the more direct evidence that SQLite used the index. Timings depend on cache and machine state, so this is not a universal speedup claim.

## Negative/ignored-index case and equivalence

`ix_orderline_product` was not used by the dashboard plan, and adding it did not change that plan. The separate control query for a direct product lookup used `product`'s integer primary key; it does not reference `order_line`, so it is not treated as evidence about the secondary index. The benchmark verified complete result equivalence for each query across all four states: four dashboard rows and 111 single-day rows.

The earlier report's approximate 45/38 ms dashboard figures and claimed `SEARCH ol` plan are superseded by this run: the current saved plan shows `SCAN ol` in every index state. This benchmark was not interleaved, so comparisons should be repeated under controlled conditions before making deployment decisions.
