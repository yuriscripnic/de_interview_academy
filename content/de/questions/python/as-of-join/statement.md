# As-Of Join of Two Time-Sorted Streams

Implement `as_of_join(left, right, tolerance_seconds)` for point-in-time joins.

- `left` records are dicts with at least `key` (str), `ts` (int), and `id`;
  sorted by `(key, ts)`.
- `right` records are dicts with `key` (str), `ts` (int), and `value`;
  sorted by `(key, ts)`.
- For each left record (preserve left input order), find the **most recent
  preceding** right record with the same `key`: the right row with the greatest
  `ts` satisfying `right.ts <= left.ts`. If multiple right rows share that
  greatest `ts`, the one appearing **later** in `right` wins.
- The match is valid only if `left.ts - right.ts <= tolerance_seconds`
  (inclusive). If there is no valid match, there is no match.
- Output one dict per left record: a copy of the left record plus
  `"matched_ts"` (int or `None`) and `"value"` (the matched right value or
  `None`). Never match a right row whose `ts` is after the left `ts`.
