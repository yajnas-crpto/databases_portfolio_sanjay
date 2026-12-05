# Task 3 — Injection demonstration notes

[`injection_demo.py`](./injection_demo.py) contrasts two ways to build the same customer-name lookup. `vulnerable()` inserts the supplied value into SQL text using an f-string; a quote in the value can change how SQLite parses the `WHERE` expression. The demonstration payload is `' OR '1'='1`, which can turn the predicate into an always-true condition.

`safe()` keeps the SQL structure fixed (`WHERE name = ?`) and passes the name as a separate bound value. SQLite treats the payload as data, not SQL syntax. Parameter binding is safer than manually escaping quotes because the database driver handles quoting and value boundaries consistently; manual escaping is easy to get wrong and can vary by encoding, data type, or SQL context. Parameters protect values, not SQL identifiers such as table or column names; identifiers should come from a fixed allowlist if they must vary.

The actual run used the saved `warehouse.db` with the repository's Python 3.14.8 environment. Output:

```text
normal   : [(1, 'Customer 1')]
injected : [(1, 'Customer 1'), (2, 'Customer 2'), (3, 'Customer 3')] ...
safe     : []
```

The vulnerable condition returned the first three rows of the broadened result; the parameter-bound lookup returned no exact name match for the payload.
