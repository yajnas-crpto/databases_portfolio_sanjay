# Task 3 — Injection demonstration notes

[`injection_demo.py`](./injection_demo.py) contrasts two ways to build the same customer-name lookup. `vulnerable()` inserts the supplied value into SQL text using an f-string; a quote in the value can change how SQLite parses the `WHERE` expression. The demonstration payload is `'<space>OR '1'='1` (without the explanatory spacing), which can turn the predicate into an always-true condition.

`safe()` keeps the SQL structure fixed (`WHERE name = ?`) and passes the name as a separate bound value. SQLite treats the payload as data, not SQL syntax. Parameter binding is safer than manually escaping quotes because the database driver handles quoting and value boundaries consistently; manual escaping is easy to get wrong and can vary by encoding, data type, or SQL context. Parameters protect values, not SQL identifiers such as table or column names; identifiers should come from a fixed allowlist if they must vary.

The script contains the demonstration code, but no actual stdout transcript is saved. Its comments describe the intended result; they are not a captured run.

```text
STUDENT INPUT REQUIRED — actual demonstration output
Environment / database used: [record actual context]
Normal lookup output: [paste actual stdout]
Injected vulnerable lookup output/error: [paste actual stdout]
Bound-parameter lookup output: [paste actual stdout]
```
