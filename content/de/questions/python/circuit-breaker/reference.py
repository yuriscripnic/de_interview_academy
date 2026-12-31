import time


class CircuitOpenError(Exception):
    pass


class CircuitBreaker:
    def __init__(self, failure_threshold=3, recovery_timeout=30.0, clock=None):
        if failure_threshold < 1:
            raise ValueError("failure_threshold must be at least 1")
        if recovery_timeout < 0:
            raise ValueError("recovery_timeout must be non-negative")
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self._clock = clock or time.monotonic
        self.state = "closed"
        self.failure_count = 0
        self._opened_at = None

    def _trip_open(self):
        self.state = "open"
        self._opened_at = self._clock()

    def call(self, fn, *args, **kwargs):
        now = self._clock()
        if self.state == "open":
            if now - self._opened_at < self.recovery_timeout:
                raise CircuitOpenError("circuit is open")
            self.state = "half_open"
        if self.state == "half_open":
            try:
                result = fn(*args, **kwargs)
            except Exception:
                self._trip_open()
                self.failure_count = self.failure_threshold
                raise
            self.state = "closed"
            self.failure_count = 0
            self._opened_at = None
            return result
        try:
            result = fn(*args, **kwargs)
        except Exception:
            self.failure_count += 1
            if self.failure_count >= self.failure_threshold:
                self._trip_open()
            raise
        self.failure_count = 0
        return result
