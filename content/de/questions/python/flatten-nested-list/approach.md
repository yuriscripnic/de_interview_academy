## Key idea

Recursion is the natural reading of the problem: for each item, if it is a
list, flatten it recursively and extend the result; otherwise append it.

## Iterative alternative

Use an explicit stack. Push the top-level items in reverse, pop one at a time,
and when it is a list push its children in reverse so they come out left to
right. Same O(n) time and O(d) stack space without recursion-limit risk.

## Pitfalls

- `itertools.chain` only flattens one level — a common wrong answer.
- Strings are iterable; check `isinstance(item, list)` rather than any iterable
  so strings remain leaves.
