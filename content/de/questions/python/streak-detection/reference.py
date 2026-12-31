from datetime import date, timedelta


def longest_streak(dates):
    if not dates:
        return 0
    unique = sorted({date.fromisoformat(value) for value in dates})
    longest = 1
    current = 1
    for previous, day in zip(unique, unique[1:]):
        if day - previous == timedelta(days=1):
            current += 1
            if current > longest:
                longest = current
        else:
            current = 1
    return longest
