import solution

now = {"t": 0.0}
breaker = solution.CircuitBreaker(failure_threshold=3, recovery_timeout=30.0, clock=lambda: now["t"])

def fail(value):
    raise ValueError(f"boom {value}")

def ok(x, y=0):
    return x + y

for _ in range(2):
    try:
        breaker.call(fail, 1)
    except ValueError:
        pass
assert breaker.state == "closed"
try:
    breaker.call(fail, 2)
except ValueError:
    pass
assert breaker.state == "open"

calls = {"n": 0}
def probe():
    calls["n"] += 1
    return "ok"

try:
    breaker.call(probe)
    raise AssertionError("expected CircuitOpenError")
except solution.CircuitOpenError:
    pass
assert calls["n"] == 0

now["t"] = 30.0
assert breaker.call(ok, 2, y=3) == 5
assert breaker.state == "closed"
