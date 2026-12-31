## Key idea

BFS explores tables in layers of hop distance, so the first time BFS reaches
`target` you have a shortest path. Keep a `parent` map from each discovered
table to the table that discovered it, then walk parents backwards from
`target` to `source` to rebuild the path.

## Deterministic tie-break

To pick the lexicographically smallest path among equal-length paths, sort each
node's outgoing neighbours before enqueueing them and process the queue FIFO.
The first discovery of a table at its layer then follows the lexicographically
earliest route.

## Complexity

Every node and edge is examined once: O(V + E) time and O(V) space. Use
`collections.deque` so `popleft()` is O(1).
