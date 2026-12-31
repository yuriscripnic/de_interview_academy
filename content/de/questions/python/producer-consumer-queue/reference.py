import queue
import threading


def process_records(records, worker, *, worker_count=2, max_queue_size=4):
    if worker_count < 1:
        raise ValueError("worker_count must be at least 1")
    if max_queue_size < 1:
        raise ValueError("max_queue_size must be at least 1")
    items = queue.Queue(maxsize=max_queue_size)
    results = []
    lock = threading.Lock()
    sentinel = object()

    def consumer():
        while True:
            item = items.get()
            try:
                if item is sentinel:
                    return
                value = worker(item)
                with lock:
                    results.append(value)
            finally:
                items.task_done()

    threads = [threading.Thread(target=consumer) for _ in range(worker_count)]
    for thread in threads:
        thread.start()
    for record in records:
        items.put(record)
    for _ in range(worker_count):
        items.put(sentinel)
    items.join()
    for thread in threads:
        thread.join()
    return results
