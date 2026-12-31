class ConnectionPool:
    def __init__(self, size, factory, health_check=lambda conn: True):
        raise NotImplementedError

    def acquire(self):
        raise NotImplementedError
