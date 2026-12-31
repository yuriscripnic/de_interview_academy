import csv
import json


def _read_chunks(path, chunk_size):
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        chunk = []
        for row in reader:
            chunk.append(dict(row))
            if len(chunk) == chunk_size:
                yield chunk
                chunk = []
        if chunk:
            yield chunk


def join_datasets(left_path, right_path, key, chunk_size):
    if chunk_size < 1:
        raise ValueError("chunk_size must be at least 1")
    index = {}
    for chunk in _read_chunks(right_path, chunk_size):
        for row in chunk:
            index.setdefault(row[key], []).append(row)
    joined = []
    for chunk in _read_chunks(left_path, chunk_size):
        for left_row in chunk:
            for right_row in index.get(left_row[key], []):
                merged = dict(left_row)
                for column, value in right_row.items():
                    if column != key:
                        merged[column] = value
                merged[key] = left_row[key]
                joined.append(merged)
    joined.sort(key=lambda row: (row[key], json.dumps(row, sort_keys=True)))
    return joined
