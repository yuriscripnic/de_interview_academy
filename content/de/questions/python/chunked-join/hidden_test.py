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
    empty = os.path.join(tmp, "empty.csv")

    # Multiple matches per key, sorting, collision overwrite rule.
    write_csv(left, ["key", "dup", "left_only"], [
        {"key": "b", "dup": "L", "left_only": "x"},
        {"key": "a", "dup": "L2", "left_only": "y"},
    ])
    write_csv(right, ["key", "dup", "right_only"], [
        {"key": "a", "dup": "R1", "right_only": "p"},
        {"key": "a", "dup": "R2", "right_only": "q"},
        {"key": "z", "dup": "Rz", "right_only": "r"},
    ])
    result = solution.join_datasets(left, right, "key", 1)
    assert result == [
        {"key": "a", "dup": "R1", "left_only": "y", "right_only": "p"},
        {"key": "a", "dup": "R2", "left_only": "y", "right_only": "q"},
    ], result

    # Empty right and header-only left.
    write_csv(empty, ["key", "v"], [])
    assert solution.join_datasets(left, empty, "key", 2) == []
    assert solution.join_datasets(empty, right, "key", 2) == []
    assert solution.join_datasets(empty, empty, "key", 2) == []

    # No matching keys.
    write_csv(right, ["key", "dup", "right_only"], [
        {"key": "zz", "dup": "R", "right_only": "r"},
    ])
    assert solution.join_datasets(left, right, "key", 5) == []

    for bad in (0, -2):
        try:
            solution.join_datasets(left, right, "key", bad)
            raise AssertionError("expected ValueError")
        except ValueError:
            pass
