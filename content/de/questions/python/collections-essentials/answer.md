- `defaultdict(list)` — group-by without key-exists checks.
- `Counter` — counting and top-K (`most_common(k)` is a heap inside).
- `deque` — O(1) at both ends; sliding windows and queues
  (`list.pop(0)` is O(n)).
- `namedtuple` / `dataclass` — typed row records instead of bare tuples.
