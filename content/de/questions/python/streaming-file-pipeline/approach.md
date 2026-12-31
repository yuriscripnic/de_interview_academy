## Key idea

Chain small generators so one record flows through the whole pipeline at a
time: read lines → parse → filter → transform. Memory stays O(1) per stage
regardless of file size, and nothing runs until the first `next()`.

## Why generators

A generator suspends at each `yield`. The file stays open inside `read_lines`'s
`with` block and closes when the consumer stops/exhausts/closes the generator —
even on a mid-stream error. This is the canonical "stream a 100GB file on 16GB
RAM" pattern.

## Pitfalls

- `list(read_lines(path))` defeats laziness.
- Holding the file open outside the generator leaks handles; keep `open` inside
  the generator's `with`.
- Bound memory per stage: never collect all lines/values to filter later.
