def moving_average(values, window):
    if window < 1:
        raise ValueError("window must be at least 1")
    if not values:
        return []
    result = []
    for index in range(len(values)):
        if index < window - 1:
            result.append(None)
        else:
            window_values = values[index - window + 1 : index + 1]
            result.append(round(sum(window_values) / window, 6))
    return result
