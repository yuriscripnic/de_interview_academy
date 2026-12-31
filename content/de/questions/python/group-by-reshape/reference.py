def group_aggregate(rows, keys):
    groups = {}
    for row in rows:
        key_tuple = tuple(row.get(key) for key in keys)
        amount = row.get("amount")
        if amount is None:
            numeric = 0.0
        elif isinstance(amount, bool):
            raise ValueError("amount must be numeric")
        elif isinstance(amount, (int, float)):
            numeric = float(amount)
        else:
            numeric = float(amount)
        bucket = groups.setdefault(key_tuple, {"count": 0, "total": 0.0})
        bucket["count"] += 1
        bucket["total"] += numeric
    result = []
    for key_tuple in sorted(groups):
        key_obj = {key: value for key, value in zip(keys, key_tuple)}
        result.append({
            "key": key_obj,
            "count": groups[key_tuple]["count"],
            "total": round(groups[key_tuple]["total"], 6),
        })
    return result
