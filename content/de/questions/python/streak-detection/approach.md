## Key idea

Parse dates with `date.fromisoformat`, deduplicate with a set, sort, then walk:
continue the current run while `day - previous == timedelta(days=1)`, otherwise
reset to 1. Track the longest run. O(n log n) due to sorting.

## Edge handling

The date arithmetic is simple; the test is edge handling: duplicates (dedupe
first), unsorted input, gaps, empty/single input, and month/year/leap-year
boundaries (`2024-02-28`, `2024-02-29`, `2024-03-01` is a 3-day streak).

## Bonus variant

To also report the current streak ending today, compare the latest date to
today (or yesterday, preserving grace for the current day).
