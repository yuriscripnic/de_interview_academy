# Longest Streak with Date Arithmetic

Given a list of ISO date strings (`"YYYY-MM-DD"`), return the length of the
longest run of consecutive calendar days.

- Duplicate dates count once (ignore duplicates).
- Input order is arbitrary.
- Empty input returns `0`; one date returns `1`.
- Consecutive means exactly one calendar day apart (use `datetime.date` and
  `timedelta(days=1)` so month/year/leap-year boundaries work).
