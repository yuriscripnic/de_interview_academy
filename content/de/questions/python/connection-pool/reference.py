from contextlib import contextmanager
import queue
import threading


class ConnectionPool:
    def __init__(self, size, factory, health_check=lambda conn: True):
        if size < 1:
            raise ValueError("size must be at least 1")
        self.size = size
        self._factory = factory
        self._health_check = health_check
        self._available = queue.Queue(maxsize=size)
        self._lock = threading.Lock()
        self.in_use = 0
        self.max_in_use = 0
        for _ in range(size):
            self._available.put(self._factory())

    @staticmethod
    def _close(conn):
        close = getattr(conn, "close", None)
        if callable(close):
            close()

    @contextmanager
    def acquire(self):
        conn = self._available.get()
        if not self._health_check(conn):
            self._close(conn)
            conn = self._factory()
        with self._lock:
            self.in_use += 1
            if self.in_use > self.max_in_use:
                self.max_in_use = self.in_use
        try:
            yield conn
        finally:
            with self._lock:
                self.in_use -= 1
            self._available.put(conn)
