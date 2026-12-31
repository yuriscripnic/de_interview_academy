from datetime import datetime


def sessionize(events, gap_seconds):
    parsed = [(str(user), datetime.fromisoformat(ts)) for user, ts in events]
    parsed.sort(key=lambda item: (item[0], item[1]))
    sessions = []
    current_user = None
    session_no = 0
    start = end = prev = None
    count = 0
    for user, ts in parsed:
        if user != current_user:
            if current_user is not None:
                sessions.append([current_user, session_no, start.isoformat(), end.isoformat(), count])
            current_user = user
            session_no = 1
            start = end = prev = ts
            count = 1
        elif (ts - prev).total_seconds() > gap_seconds:
            sessions.append([current_user, session_no, start.isoformat(), end.isoformat(), count])
            session_no += 1
            start = end = prev = ts
            count = 1
        else:
            end = ts
            prev = ts
            count += 1
    if current_user is not None:
        sessions.append([current_user, session_no, start.isoformat(), end.isoformat(), count])
    return sessions
