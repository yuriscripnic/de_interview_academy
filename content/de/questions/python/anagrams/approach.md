## Key idea

Compare character frequencies: walk `a` and count each character in a dict, then
walk `b` and decrement each count. If a character is missing or any count goes
negative, the strings are not anagrams; with equal lengths and no negative
counts, every count is zero.

## Trade-off

- Counting: O(n) time, O(k) space (k = distinct characters) and the preferred
  interview answer.
- Sorting both strings and comparing is a short O(n log n) alternative, but
  avoid it as the primary answer unless the interviewer asks for a one-liner.

## Edge cases

Different lengths fail immediately in O(1). Decide case sensitivity and
whitespace rules explicitly from the statement before coding.
