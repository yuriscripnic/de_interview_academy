import random
import solution

original_sleep = solution.time.sleep
sleeps = []
solution.time.sleep = sleeps.append
try:
    # Deterministic jitter sequence matches injected rng.
    rng = random.Random(7)
    expected = [rng.uniform(0, 1.0), rng.uniform(0, 2.0)]

    attempts = {"n": 0}

    @solution.retry(max_attempts=3, base_delay=1.0, max_delay=10.0, rng=random.Random(7))
    def always_fails():
        attempts["n"] += 1
        raise RuntimeError("nope")

    try:
        always_fails()
        raise AssertionError("should have raised")
    except RuntimeError:
        pass
    assert attempts["n"] == 3
    assert len(sleeps) == 2
    assert abs(sleeps[0] - expected[0]) < 1e-12
    assert abs(sleeps[1] - expected[1]) < 1e-12

    # No jitter: exact exponential delays and max_delay cap.
    sleeps.clear()
    calls = {"n": 0}

    @solution.retry(max_attempts=4, base_delay=0.5, max_delay=0.75, jitter=False)
    def fail_four():
        calls["n"] += 1
        raise ValueError("x")

    try:
        fail_four()
    except ValueError:
        pass
    assert calls["n"] == 4
    assert sleeps == [0.5, 0.75, 0.75]

    # Success on first attempt never sleeps.
    sleeps.clear()

    @solution.retry(max_attempts=2, base_delay=1.0, jitter=False)
    def ok():
        return 42

    assert ok() == 42
    assert sleeps == []

    # max_attempts < 1 rejected.
    try:
        solution.retry(max_attempts=0)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
finally:
    solution.time.sleep = original_sleep
