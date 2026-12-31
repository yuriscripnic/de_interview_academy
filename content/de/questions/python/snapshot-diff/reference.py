def diff_snapshots(old, new, key):
    old_map = {row[key]: row for row in old}
    new_map = {row[key]: row for row in new}
    inserted = [new_map[k] for k in sorted(new_map.keys() - old_map.keys())]
    deleted = [old_map[k] for k in sorted(old_map.keys() - new_map.keys())]
    updated = [
        {"key": k, "old": old_map[k], "new": new_map[k]}
        for k in sorted(old_map.keys() & new_map.keys())
        if old_map[k] != new_map[k]
    ]
    return {"inserted": inserted, "deleted": deleted, "updated": updated}
