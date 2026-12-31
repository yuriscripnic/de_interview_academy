# Topological Sort of a Dependency DAG

Implement `topo_sort(nodes, edges)` using Kahn's algorithm.

- `nodes` is a list of unique node names (strings).
- `edges` is a list of `[u, v]` pairs meaning `u` must come before `v`.
- Return a topological ordering that is the **lexicographically smallest**
  valid order: at each step choose the smallest available zero-in-degree node
  (use a min-heap).
- Duplicate edges are counted once (ignore duplicates).
- Return `None` if any edge references a node not in `nodes`, or if the graph
  contains a cycle (including a self-loop).
- If `nodes` is empty and `edges` is empty, return `[]`.
