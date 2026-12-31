from collections import deque


class HitCounter:
    def __init__(self, window_seconds: int) -> None:
        if window_seconds < 1:
            raise ValueError("window_seconds must be at least 1")
        self.window_seconds = window_seconds
        self._hits = deque()

    def hit(self, timestamp: int) -> None:
        self._hits.append(timestamp)

    def count(self, timestamp: int) -> int:
        cutoff = timestamp - self.window_seconds
        while self._hits and self._hits[0] <= cutoff:
            self._hits.popleft()
        return len(self._hits)
