# Flatten a Nested List

Convert an arbitrarily nested list into a single flat list, preserving
left-to-right order.

- Only `list` values are recursed into. Strings and every other non-list value
  are leaves and are kept intact.
- Empty sublists contribute nothing.
- The input may be nested deeply; an iterative solution avoids Python's
  recursion limit.

Implement `flatten(nested: list) -> list`.
