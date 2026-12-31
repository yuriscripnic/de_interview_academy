## Key idea

Track values you have seen in a `set`. When a value is already in `seen` and
has not been reported yet, append it to the result. This is O(n) time and O(k)
extra space and preserves first-detection order.

## Why not rely on a set of duplicates?

Building `dups` as a set and converting it to a list at the end loses the
first-detection order. Keep a separate `reported` set if you want to append
immediately.

## Other options to mention

- Sorting groups duplicates next to each other in O(n log n).
- If integers are guaranteed to be in `[1, n]`, negating values in place
  finds duplicates in O(1) extra space, but it mutates the input.
