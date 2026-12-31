def as_of_join(left, right, tolerance_seconds):
    right_by_key = {}
    for row in right:
        right_by_key.setdefault(row["key"], []).append(row)
    pointers = {key: -1 for key in right_by_key}
    results = []
    for left_row in left:
        key = left_row["key"]
        rows = right_by_key.get(key, [])
        idx = pointers.get(key, -1)
        while idx + 1 < len(rows) and rows[idx + 1]["ts"] <= left_row["ts"]:
            idx += 1
        pointers[key] = idx
        matched = None
        if idx >= 0:
            candidate = rows[idx]
            if left_row["ts"] - candidate["ts"] <= tolerance_seconds:
                matched = candidate
        output = dict(left_row)
        output["matched_ts"] = matched["ts"] if matched is not None else None
        output["value"] = matched["value"] if matched is not None else None
        results.append(output)
    return results
