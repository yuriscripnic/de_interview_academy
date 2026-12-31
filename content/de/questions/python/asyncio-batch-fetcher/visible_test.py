import asyncio
import solution

async def main():
    delays = []
    async def fake_sleep(delay):
        delays.append(delay)

    active = {"current": 0, "max": 0}
    attempts = {}
    async def fetcher(item):
        active["current"] += 1
        active["max"] = max(active["max"], active["current"])
        attempts[item] = attempts.get(item, 0) + 1
        await asyncio.sleep(0)
        active["current"] -= 1
        if item % 2 == 0 and attempts[item] == 1:
            raise RuntimeError("transient")
        return item * 10

    result = await solution.fetch_all(
        [1, 2, 3, 4, 5], fetcher, concurrency=2, max_retries=1,
        base_delay=0.25, sleep=fake_sleep,
    )
    assert result == [10, 20, 30, 40, 50]
    assert active["max"] <= 2
    assert attempts[2] == 2 and attempts[4] == 2
    assert len(delays) == 2 and all(d == 0.25 for d in delays)

asyncio.run(main())
