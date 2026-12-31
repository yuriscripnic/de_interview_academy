import solution

class Conn:
    def __init__(self, cid):
        self.cid = cid
        self.closed = False
    def close(self):
        self.closed = True

created = []
def factory():
    conn = Conn(len(created))
    created.append(conn)
    return conn

pool = solution.ConnectionPool(2, factory)
assert len(created) == 2
with pool.acquire() as c1:
    assert pool.in_use == 1
    assert c1.cid in (0, 1)
with pool.acquire() as c2:
    assert pool.in_use == 1
assert pool.in_use == 0
assert pool.max_in_use == 1
