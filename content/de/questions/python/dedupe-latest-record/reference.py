def dedupe_latest(records, key, ts_field):
    latest = {}
    for record in records:
        k = record[key]
        if k not in latest or record[ts_field] >= latest[k][ts_field]:
            latest[k] = record
    return [latest[k] for k in sorted(latest)]
