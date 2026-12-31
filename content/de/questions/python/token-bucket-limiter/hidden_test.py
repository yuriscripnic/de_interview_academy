import solution

# Fractional refill, clock rollback, burst cap, validation.
now = {"t": 10.0}
bucket = solution.TokenBucket(3, 1.0, lambda: now["t"])
assert [bucket.allow() for _ in range(4)] == [True, True, True, False]

now["t"] = 9.0  # clock went backwards: no refill
assert bucket.allow() is False
now["t"] = 10.5
assert bucket.allow() is False  # only 0.5 token
now["t"] = 11.0
assert bucket.allow() is True
assert bucket.allow() is False
now["t"] = 100.0  # capped at capacity, not hundreds of tokens
assert [bucket.allow() for _ in range(4)] == [True, True, True, False]

for args in ((0, 1.0, lambda: 0), (1, 0, lambda: 0), (-1, 1, lambda: 0)):
    try:
        solution.TokenBucket(*args)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
