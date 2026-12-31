import csv
import os
import tempfile
import solution

def write_csv(path, fieldnames, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

with tempfile.TemporaryDirectory() as tmp:
    left = os.path.join(tmp, "left.csv")
    right = os.path.join(tmp, "right.csv")
    write_csv(left, ["id", "name"], [
        {"id": "1", "name": "a"}, {"id": "2", "name": "b"},
        {"id": "3", "name": "c"}, {"id": "4", "name": "d"}, {"id": "5", "name": "e"},
    ])
    write_csv(right, ["id", "score"], [
        {"id": "3", "score": "30"}, {"id": "1", "score": "10"}, {"id": "9", "score": "90"},
    ])
    result = solution.join_datasets(left, right, "id", 2)
    assert result == [
        {"id": "1", "name": "a", "score": "10"},
        {"id": "3", "name": "c", "score": "30"},
    ], result
