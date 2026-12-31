import functools
import random
import time


def retry(max_attempts=3, base_delay=0.1, max_delay=1.0, jitter=True, rng=None):
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 0
            while True:
                attempt += 1
                try:
                    return func(*args, **kwargs)
                except Exception:
                    if attempt >= max_attempts:
                        raise
                    delay = min(max_delay, base_delay * (2 ** (attempt - 1)))
                    if jitter:
                        generator = rng if rng is not None else random
                        delay = generator.uniform(0, delay)
                    time.sleep(delay)

        return wrapper

    return decorator
