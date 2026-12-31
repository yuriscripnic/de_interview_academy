# Streaming File Pipeline

Implement three generator functions for a lazy file-processing pipeline:

- `read_lines(path)` yields each line of the file at `path` (including its
  line text) using a `with open(...)` block. It must be lazy and close the file
  when the generator finishes or is closed.
- `even_squares(lines)` consumes an iterable of line strings, strips whitespace,
  skips blank lines, parses each remaining line as an integer, and yields the
  square of each even integer. Odd values are skipped.
- `process_file(path)` returns a generator yielding `even_squares(read_lines(path))`
  — do not materialize the file.

Laziness matters: creating the generator or requesting one item must read only
as many lines as needed to produce that item.
