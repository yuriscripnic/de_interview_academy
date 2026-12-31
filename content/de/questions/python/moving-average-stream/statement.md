# Moving Average over a Stream

Implement `moving_average(values: list[float], window: int) -> list[float | None]`.

- Output has the same length as `values`.
- For index `i < window - 1` the output is `None` (not enough values yet).
- For `i >= window - 1`, output is the average of the trailing window
  `values[i - window + 1 : i + 1]`, rounded to 6 decimal places with
  `round(..., 6)`.
- If `values` is empty return `[]`; if `window > len(values)` return all `None`.
- Raise `ValueError` if `window < 1`.
