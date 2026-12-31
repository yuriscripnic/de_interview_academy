## Key idea

Accumulate items into a list and `yield` it once it reaches `size`, then start
a fresh list. Memory is O(batch size), not O(stream size).

## Details

Python 3.12 has `itertools.batched(iterable, n)` which does this; mention it
and then implement the generator manually — that is the interview question.

## Edge cases

- Empty input yields no batches.
- `size` larger than the input yields one short batch.
- Exact multiples yield no trailing empty batch.
- Validate `size >= 1`; a zero or negative size would loop forever or be
  meaningless.
