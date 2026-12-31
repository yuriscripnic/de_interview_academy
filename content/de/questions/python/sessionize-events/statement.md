# Sessionize Events by Inactivity Gap

Each event is `[user_id, iso_ts]` where `user_id` is a string and `iso_ts` is a
naive ISO-8601 timestamp string (e.g. `"2026-01-01T10:00:00"`). Input events
may be unsorted.

Group each user's events into sessions:

- Sort events by `(user_id, parsed timestamp)`.
- A new session starts when the gap from the **previous event** is strictly
  greater than `gap_seconds` (`>`, so an exact gap continues the session).
- Session numbers start at 1 per user and increase in time order.
- Output one row per session:
  `[user_id, session_no, start_iso, end_iso, event_count]`, where `start_iso`
  is the first event timestamp, `end_iso` the last, formatted with
  `datetime.isoformat()`, and `event_count` counts events in the session.
- Order output by `user_id` ascending, then session order (start ascending).
- Empty input returns `[]`.
