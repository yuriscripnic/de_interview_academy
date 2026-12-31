## Key idea

With sorted data, a quantile is an order-statistic lookup: compute
`index = q * (n - 1)`, interpolate linearly between the neighbouring elements,
and round to 6 decimals. O(1) time on a list.

## Streaming / unsorted data

For a stream you can count and use `itertools.islice` to seek to the rank
without materializing the list; for unsorted huge data, t-digest or GK sketches
give approximate quantiles in bounded memory. State exact-if-sorted vs
approximate-if-streamed in an interview.

## Pitfalls

Do not confuse percentile (0–100) with quantile (0–1); interpolate rather than
returning the nearest rank, and round to make float noise deterministic.
