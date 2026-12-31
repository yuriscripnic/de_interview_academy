# Merge K Sorted Files

Implement `merge_sorted_files(paths)` as a generator that performs a k-way
merge of text files.

- Each file contains one item per line, newline-terminated, and is already
  sorted in ascending **lexicographic string order** (use `heapq.merge`, do not
  load any file fully).
- Yield each line with the trailing newline stripped, in globally sorted order,
  preserving duplicate lines.
- Close all opened files when the generator finishes or is closed.
- Handle empty files and an empty `paths` list (yield nothing).
