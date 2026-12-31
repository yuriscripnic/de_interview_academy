import asyncio


async def fetch_all(items, fetcher, *, concurrency=3, max_retries=2, base_delay=0.01, sleep=None):
    if concurrency < 1:
        raise ValueError("concurrency must be at least 1")
    if max_retries < 0:
        raise ValueError("max_retries must be non-negative")
    if base_delay < 0:
        raise ValueError("base_delay must be non-negative")
    sleep_fn = sleep or asyncio.sleep
    semaphore = asyncio.Semaphore(concurrency)
    results = [None] * len(items)

    async def run_one(index, item):
        async with semaphore:
            attempt = 0
            while True:
                try:
                    results[index] = await fetcher(item)
                    return
                except Exception:
                    if attempt >= max_retries:
                        raise
                    await sleep_fn(base_delay * (2 ** attempt))
                    attempt += 1

    async with asyncio.TaskGroup() as group:
        for index, item in enumerate(items):
            group.create_task(run_one(index, item))
    return results
