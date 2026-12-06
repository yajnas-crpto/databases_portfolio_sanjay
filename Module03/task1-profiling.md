# Task 1: Ask the LLM, then check the plan

**Prompt:** "SQLite schema: `customer`, `product`, `orders`, `order_line`. Write a query that returns, for each city, the number of distinct customers and the total revenue (sum of `qty*price`) of orders placed in 2025, ordered by revenue descending."

**LLM Generated SQL:**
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

**Correctness:** Yes, it is correct. It uses `COUNT(DISTINCT)` and safely scopes the date.

**My Predicted Plan:** SCAN customer, SCAN orders, SEARCH order_line, SEARCH product.

**Actual result and plan (read-only recheck, 30 November 2026):**

```text
Bielefeld|500|11242176.0
Gütersloh|500|8422344.0
Münster|500|5493504.0
Paderborn|500|2815656.0
```

```text
QUERY PLAN
|--SCAN ol
|--SEARCH o USING INTEGER PRIMARY KEY (rowid=?)
|--SEARCH c USING INTEGER PRIMARY KEY (rowid=?)
|--SEARCH p USING INTEGER PRIMARY KEY (rowid=?)
|--USE TEMP B-TREE FOR GROUP BY
|--USE TEMP B-TREE FOR count(DISTINCT)
`--USE TEMP B-TREE FOR ORDER BY
```

This current plan differs from the earlier saved plan description, which reported an automatic covering-index search of `order_line`. The current read-only run scans `order_line` and performs primary-key lookups for the joined tables. It still uses temporary B-trees for grouping, distinct counting, and ordering. Plans can differ with database contents, statistics, and SQLite build; the current transcript supersedes the earlier text for this database on this run.
