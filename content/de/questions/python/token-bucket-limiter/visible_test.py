import solution

now = {"t": 0.0}
bucket = solution.TokenBucket(2, 0.5, lambda: now["t"])
assert bucket.allow() is True
assert bucket.allow() is True
assert bucket.allow() is False
now["t"] = 2.0
assert bucket.allow() is True
assert bucket.allow() is False
now["t"] = 6.0
assert bucket.allow() is True
assert bucket.allow() is True
assert bucket.allow() is False
