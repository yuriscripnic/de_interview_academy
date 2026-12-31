## Key idea

Use two passes with a frequency map. Pass 1 counts every character in O(n).
Pass 2 scans `s` in original order and returns the first character with count
equal to 1.

## Why two passes?

A one-pass "keep only characters seen once" approach cannot answer "first"
correctly because a character seen early may repeat later. You need the full
counts before deciding which earliest position survives.

## Variant

Returning the index instead of the character (LeetCode 387) is the same two
passes with `enumerate()`.
