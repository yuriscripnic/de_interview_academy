## Key idea

Combine a hash map with a doubly linked list:

- The map gives O(1) lookup from key to node.
- The doubly linked list keeps recency order: head = most recent, tail = least
  recent. Inserting or removing a known node is O(1).
- Sentinel head and tail nodes remove edge cases (empty list, single node).

## Operations

- `get`: remove the node and add it to the front; return its value or `-1`.
- `put`: if the key exists, update the value and move the node to the front.
  Otherwise evict `tail.prev` when full, then add the new node at the front.

## Shortcut worth mentioning

`collections.OrderedDict` (or a plain dict with preservation of insertion
order) does this in a few lines. Say you know it, then implement the linked
list version when asked from scratch.
