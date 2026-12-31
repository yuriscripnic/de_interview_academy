import heapq


def merge_sorted_files(paths):
    files = [open(path, "r", encoding="utf-8") for path in paths]
    try:
        iterators = [
            (line.rstrip("\n") for line in handle) for handle in files
        ]
        yield from heapq.merge(*iterators)
    finally:
        for handle in files:
            handle.close()
