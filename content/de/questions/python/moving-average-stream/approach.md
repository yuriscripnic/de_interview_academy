## Key idea

Maintain a sliding window with `collections.deque(maxlen=window)` and a running
sum (or simply sum the last `window` items): O(1) per element, O(window) memory.
The problem tests sliding windows over streams; for a huge stream process each
value as it arrives and yield aligned outputs.

## Details

- Output must stay aligned with input: leading `None`s for the first
  `window - 1` positions.
- Rounding to 6 decimals is part of the contract to avoid float noise in tests.
- A cumulative average is a different variant (running sum / count); state
  which one the question asks.

## Deque vs running sum

`sum(values[i-window+1:i+1])` is O(window) per element; deque + running sum is
O(1) amortized and is the expected interview answer for large windows.
