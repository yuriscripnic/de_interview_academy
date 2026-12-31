## Key idea

Build a downstream adjacency map `built_from -> [builds]` and run DFS from
`seed`, collecting every visited table. Return the collected set sorted.

## Iterative vs recursive

Recursive DFS is elegant but Python's recursion limit (~1000 frames) crashes on
long dependency chains. Use an explicit stack with a visited set; push children
in reverse if you want a deterministic visit order. Each table and edge is
processed once: O(V + E) time and O(V) space.

## Cycle safety

A visited set checked before pushing a table prevents infinite traversal when
lineage accidentally contains a loop. Diamond joins are naturally visited once.
