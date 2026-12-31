import time


class CircuitOpenError(Exception):
    pass


class CircuitBreaker:
    def __init__(self, failure_threshold=3, recovery_timeout=30.0, clock=None):
        raise NotImplementedError

    def call(self, fn, *args, **kwargs):
        raise NotImplementedError
