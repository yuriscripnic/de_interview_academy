import threading
import time
import solution

class Conn:
    def __init__(self, cid, healthy=True):
        self.cid = cid
        self.healthy = healthy
        self.closed = False
    def close(self):
        self.closed = True

counter = {"n": 0}
def factory():
    counter["n"] += 1
    return Conn(counter["n"] - 1)

pool = solution.ConnectionPool(2, factory, health_check=lambda c: c.healthy)
# Break one pooled connection before acquiring; it should be replaced.
broken = None
with pool.acquire() as c:
    broken = c
broken.healthy = False
with pool.acquire() as c:
    assert c is not broken
    assert not c.healthy or c.cid != broken.cid

# Exception inside with still releases the connection.
try:
    with pool.acquire() as c:
        raise RuntimeError("x")
except RuntimeError:
    pass
assert pool.in_use == 0
with pool.acquire() as c:
    assert c is not None

# Concurrent acquisition never exceeds pool size and blocks until released.
in_use_seen = []
lock = threading.Lock()
def worker():
    with pool.acquire() as conn:
        with lock:
            in_use_seen.append(pool.in_use)
        time.sleep(0.005)

threads = [threading.Thread(target=worker) for _ in range(8)]
for t in threads:
    t.start()
for t in threads:
    t.join()
assert pool.in_use == 0
assert pool.max_in_use <= 2
assert pool.max_in_use == 2
assert all(v <= 2 for v in in_use_seen)

try:
    solution.ConnectionPool(0, factory)
    raise AssertionError("expected ValueError")
except ValueError:
    pass
