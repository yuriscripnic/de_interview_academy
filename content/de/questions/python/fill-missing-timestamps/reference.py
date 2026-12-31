from datetime import datetime, timedelta


def fill_timestamps(points, step_seconds):
    if step_seconds <= 0:
        raise ValueError("step_seconds must be positive")
    if not points:
        return []
    parsed = [(datetime.fromisoformat(ts), value) for ts, value in points]
    start = parsed[0][0]
    last_ts = parsed[-1][0]
    delta = timedelta(seconds=step_seconds)
    output = []
    idx = 0
    current_value = None
    t = start
    while t <= last_ts:
        while idx < len(parsed) and parsed[idx][0] <= t:
            current_value = parsed[idx][1]
            idx += 1
        output.append([t.isoformat(), current_value])
        t += delta
    if output[-1][0] != last_ts.isoformat():
        output.append([last_ts.isoformat(), parsed[-1][1]])
    return output
