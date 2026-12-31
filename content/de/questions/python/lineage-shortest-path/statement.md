# Lineage: Shortest Path

You are given warehouse lineage edges `[built_from, builds]`, meaning the table
`builds` is built directly from `built_from`. Edges are directed downstream.

Return the shortest downstream path from `source` to `target`, including both
endpoints as a list of table names, or `None` if `target` is unreachable.

- If `source == target`, return `[source]` even if it is not in `edges`.
- If several shortest paths exist, return the **lexicographically smallest**
  path (compare the list of table names element by element).
- Traversal is directed: do not travel upstream.

Implement `shortest_path(edges: list[list[str]], source: str, target: str) -> list[str] | None`.
