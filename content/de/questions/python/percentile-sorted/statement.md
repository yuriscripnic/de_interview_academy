# Quantile from Sorted Values

Implement `quantile(sorted_values: list[float], q: float) -> float`.

- `sorted_values` is already sorted ascending and non-empty.
- `q` is a fraction in `[0, 1]` (e.g. `0.5` is the median, `0.9` the 90th
  percentile).
- Use **linear interpolation** between order statistics:
  - `index = q * (n - 1)`
  - `lower = floor(index)`, `upper = ceil(index)`, `fraction = index - lower`
  - result = `values[lower] + fraction * (values[upper] - values[lower])`
  - for `n == 1`, return that single value.
- Return the result as a float rounded to 6 decimal places with `round(..., 6)`.
- Raise `ValueError` if `sorted_values` is empty or `q` is outside `[0, 1]`.
