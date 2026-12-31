Regex over FROM/JOIN clauses: `r'\b(?:FROM|JOIN)\s+([a-zA-Z_][\w.]*)'`,
case-insensitive, dedupe preserving order. Then name the limits honestly —
subqueries, CTEs, comments, quoted identifiers — and say a real sqlparse/
sqlglot parser takes over in production. "Stdlib first, know where it breaks"
is the tested skill.
Code: pending
