import solution

# Threshold 1 opens immediately; probe failure reopens with new cooldown.
now = {"t": 5.0}
breaker = solution.CircuitBreaker(failure_threshold=1, recovery_timeout=10.0, clock=lambda: now["t"])
try:
    breaker.call(lambda: 1 / 0)
except ZeroDivisionError:
    pass
assert breaker.state == "open"

now["t"] = 15.0  # cooldown elapsed, probe fails -> reopen
try:
    breaker.call(lambda: 1 / 0)
except ZeroDivisionError:
    pass
assert breaker.state == "open"

now["t"] = 20.0  # still within new cooldown (opened at 15)
try:
    breaker.call(lambda: "never")
    raise AssertionError("expected CircuitOpenError")
except solution.CircuitOpenError:
    pass

# Success resets failure count so intermittent failures do not trip.
now2 = {"t": 0.0}
b2 = solution.CircuitBreaker(failure_threshold=3, recovery_timeout=5.0, clock=lambda: now2["t"])
def failing():
    raise RuntimeError("x")
for _ in range(2):
    try:
        b2.call(failing)
    except RuntimeError:
        pass
assert b2.state == "closed" and b2.failure_count == 2
assert b2.call(lambda: "good") == "good"
assert b2.failure_count == 0
for _ in range(2):
    try:
        b2.call(failing)
    except RuntimeError:
        pass
assert b2.state == "closed"

# Half-open probe failure reopens; recovery_timeout=0 allows immediate probe.
now3 = {"t": 0.0}
b3 = solution.CircuitBreaker(failure_threshold=1, recovery_timeout=0.0, clock=lambda: now3["t"])
try:
    b3.call(failing)
except RuntimeError:
    pass
try:
    b3.call(failing)
except RuntimeError:
    pass
assert b3.state == "open"
now3["t"] = 1.0
assert b3.call(lambda: "recovered") == "recovered"
assert b3.state == "closed"

# Validation and argument forwarding.
for kwargs in ({"failure_threshold": 0}, {"recovery_timeout": -1}):
    try:
        solution.CircuitBreaker(**kwargs)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
b4 = solution.CircuitBreaker(clock=lambda: 0)
assert b4.call(lambda a, b: a * b, 3, b=4) == 12
