# Task 4 — One query from relational algebra to plan

This is an individual explanation of the dashboard query in [`task1-profiling.md`](./task1-profiling.md). It does not reuse the separate pod algebra example in [`sql-notes.md`](./sql-notes.md).

## SQL query

```sql
SELECT c.city, COUNT(DISTINCT c.customer_id) AS customers,
       SUM(ol.qty * p.price) AS revenue
FROM customer c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_line ol ON ol.order_id = o.order_id
JOIN product p ON p.product_id = ol.product_id
WHERE o.ordered_on >= '2025-01-01' AND o.ordered_on < '2026-01-01'
GROUP BY c.city
ORDER BY revenue DESC;
```

## Extended relational algebra

Let `C`, `O`, `L`, and `P` be the customer, orders, order_line, and product relations. First select 2025 orders, join the relations on the same keys as SQL, then project the attributes needed for the aggregate:

```text
R := π(city, customer_id, qty, price)
     (C ⋈[C.customer_id = O.customer_id]
        (σ[ordered_on >= '2025-01-01' AND ordered_on < '2026-01-01'](O)
         ⋈[O.order_id = L.order_id]
         L ⋈[L.product_id = P.product_id] P))

G := γ[city; COUNT_DISTINCT(customer_id) → customers,
          SUM(qty × price) → revenue](R)

Result := τ[revenue DESC](G)
```

`σ` (selection) applies the half-open date range to orders. `⋈` (join) connects each order to its customer and each order line to its order and product. `π` (projection) keeps the city, customer identifier, quantity, and price needed downstream. `γ` (grouping/aggregation) groups by city, counts distinct customers, and sums line revenue. `τ` orders the groups by revenue descending. The algebra uses extended operators for grouping, aggregation, and ordering; basic relational algebra alone does not include those SQL aggregates.

## Why the expressions match

Both forms select the same 2025 order range, use the same join keys, compute each line's `qty * price`, aggregate by city, count distinct customers, and sort by the revenue alias. The half-open date range includes dates from January 1 through December 31 without depending on a timestamp's time-of-day. SQL's aggregate operates over the joined rows; the algebra's `γ` expresses that same logical grouping.

## Relationship to the saved plan

The saved plan in `task1-profiling.md` records scans of `customer` and `orders`, an automatic covering-index search of `order_line` by `order_id`, and an integer-primary-key search of `product`. It also records temporary B-trees for grouping and ordering. These operators are a physical execution strategy for the logical selection, joins, grouping, and sort above. This explanation refers to the saved plan; no query was rerun for this write-up.
