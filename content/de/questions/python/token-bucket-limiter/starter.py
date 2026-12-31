class TokenBucket:
    def __init__(self, capacity, refill_rate, clock):
        raise NotImplementedError

    def allow(self):
        raise NotImplementedError
