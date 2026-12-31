import time
import solution

result = solution.process_records(range(10), lambda x: x * x, worker_count=2, max_queue_size=3)
assert sorted(result) == [i * i for i in range(10)]
assert solution.process_records([], lambda x: x) == []
assert len(solution.process_records([1], lambda x: x, worker_count=1, max_queue_size=1)) == 1
