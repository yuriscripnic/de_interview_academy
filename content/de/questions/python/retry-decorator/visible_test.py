import random
import solution

original_sleep = solution.time.sleep
sleeps = []
solution.time.sleep = sleeps.append
try:
    calls = {"n": 0}

    @solution.retry(max_attempts=3, base_delay=1.0, max_delay=10.0, rng=random.Random(0))
    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise ValueError("boom")
        return "ok"

    assert flaky() == "ok"
    assert calls["n"] == 3
    assert len(sleeps) == 2
    assert 0 <= sleeps[0] <= 1
    assert 0 <= sleeps[1] <= 2
    assert flaky.__name__ == "flaky"
finally:
    solution.time.sleep = original_sleep
