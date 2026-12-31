## Key idea

Strings are immutable in Python, so build a list of characters walking the
string from the last index down to `0`, then join it with `"".join(chars)`.

## Why not string concatenation in a loop?

`result = ch + result` copies the whole string on every iteration, which is
O(n^2) in the worst case. Appending to a list and joining once is O(n).

## Variant

If asked to reverse a mutable list of characters in place, use two pointers
from both ends, swapping until they meet: O(n) time and O(1) extra space.
