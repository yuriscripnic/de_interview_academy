import math


def quantile(sorted_values, q):
    if not sorted_values:
        raise ValueError("sorted_values must not be empty")
    if q < 0 or q > 1:
        raise ValueError("q must be between 0 and 1")
    count = len(sorted_values)
    if count == 1:
        return round(float(sorted_values[0]), 6)
    index = q * (count - 1)
    lower = math.floor(index)
    upper = math.ceil(index)
    fraction = index - lower
    value = sorted_values[lower] + fraction * (sorted_values[upper] - sorted_values[lower])
    return round(float(value), 6)
