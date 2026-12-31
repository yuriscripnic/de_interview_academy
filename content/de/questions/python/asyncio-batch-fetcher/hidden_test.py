import asyncio
import solution

async def main():
    # Empty input.
    async def never(item):
        raise AssertionError("should not be called")
    assert await solution.fetch_all([], never) == []

    # Retry exhaustion raises ExceptionGroup with the original error.
    attempts = {"n": 0}
    async def always_fail(item):
        attempts["n"] += 1
        raise RuntimeError("down")
    async def no_sleep(delay):
        pass
    try:
        await solution.fetch_all(["x"], always_fail, max_retries=2, base_delay=0.5, sleep=no_sleep)
        raise AssertionError("expected ExceptionGroup")
    except ExceptionGroup as group:
        assert any(isinstance(exc, RuntimeError) for exc in group.exceptions)
    assert attempts["n"] == 3

    # Backoff delays double; results stay in input order despite out-of-order completion.
    delays = []
    async def record_sleep(delay):
        delays.append(delay)
    done_order = []
    a_attempts = {"n": 0}
    async def flaky(item):
        if item == "a" and a_attempts["n"] == 0:
            a_attempts["n"] += 1
            done_order.append("a1")
            raise ValueError("a failed")
        await asyncio.sleep(0)
        done_order.append(item)
        return item.upper()
    result = await solution.fetch_all(["b", "a", "c"], flaky, concurrency=3, max_retries=1, base_delay=0.5, sleep=record_sleep)
    assert result == ["B", "A", "C"], result
    assert delays == [0.5], delays

    # Concurrency 1 serializes fetches.
    active = {"current": 0, "max": 0}
    async def slow(item):
        active["current"] += 1
        active["max"] = max(active["max"], active["current"])
        await asyncio.sleep(0)
        active["current"] -= 1
        return item
    assert await solution.fetch_all([1, 2, 3], slow, concurrency=1) == [1, 2, 3]
    assert active["max"] == 1

    # Backoff doubles over multiple retries.
    delays.clear()
    async def fail_twice(item):
        fail_twice.count += 1
        if fail_twice.count <= 2:
            raise RuntimeError("x")
        return "ok"
    fail_twice.count = 0
    assert await solution.fetch_all(["i"], fail_twice, concurrency=1, max_retries=2, base_delay=0.5, sleep=record_sleep) == ["ok"]
    assert delays == [0.5, 1.0], delays

    for kwargs in ({"concurrency": 0}, {"max_retries": -1}, {"base_delay": -0.1}):
        try:
            await solution.fetch_all([1], slow, **kwargs)
            raise AssertionError("expected ValueError")
        except ValueError:
            pass

asyncio.run(main())
