# Lineage: Affected Tables

You are given warehouse lineage edges `[built_from, builds]`, meaning the table
`builds` is built directly from `built_from`.

If `seed` becomes corrupted, return a **sorted** list of every table affected
downstream — that is, `seed` and every table reachable from `seed` following
downstream edges.

- Include `seed` itself in the result.
- Edges may repeat, form diamonds, or contain cycles; do not loop forever.
- If `seed` does not appear in any edge, return `[seed]`.

Implement `affected_tables(edges: list[list[str]], seed: str) -> list[str]`.
