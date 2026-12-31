from collections import deque


class HitCounter:
    def __init__(self, window_seconds: int) -> None:
        raise NotImplementedError

    def hit(self, timestamp: int) -> None:
        raise NotImplementedError

    def count(self, timestamp: int) -> int:
        raise NotImplementedError
