import threading
import time
import solution

# Bounded queue is actually used with maxsize.
created = []
original_queue = solution.queue.Queue

class RecordingQueue(original_queue):
    def __init__(self, maxsize=0):
        created.append(maxsize)
        super().__init__(maxsize)

solution.queue.Queue = RecordingQueue
try:
    seen = []
    lock = threading.Lock()
    active = {"current": 0, "max": 0}

    def worker(value):
        with lock:
            active["current"] += 1
            active["max"] = max(active["max"], active["current"])
        time.sleep(0.001)
        with lock:
            active["current"] -= 1
            seen.append(value)
        return value * 2

    results = solution.process_records(range(40), worker, worker_count=4, max_queue_size=5)
finally:
    solution.queue.Queue = original_queue
assert created == [5], created
assert sorted(results) == [i * 2 for i in range(40)]
assert sorted(seen) == list(range(40))
assert len(results) == 40
assert active["max"] <= 4

# Empty input still cleanly shuts down all consumers.
assert solution.process_records([], lambda x: x, worker_count=3) == []

for bad in ({"worker_count": 0}, {"max_queue_size": 0}):
    try:
        solution.process_records([], lambda x: x, **bad)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
