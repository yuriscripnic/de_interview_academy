class LRUCache:
    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self._nodes: dict[int, list] = {}
        # Doubly linked list with sentinel head (MRU side) and tail (LRU side).
        self._head: dict[str, object] = {"key": None, "value": None, "prev": None, "next": None}
        self._tail: dict[str, object] = {"key": None, "value": None, "prev": None, "next": None}
        self._head["next"] = self._tail
        self._tail["prev"] = self._head

    def _remove(self, node: dict) -> None:
        prev_node = node["prev"]
        next_node = node["next"]
        prev_node["next"] = next_node
        next_node["prev"] = prev_node

    def _add_front(self, node: dict) -> None:
        first = self._head["next"]
        node["prev"] = self._head
        node["next"] = first
        first["prev"] = node
        self._head["next"] = node

    def get(self, key: int) -> int:
        node = self._nodes.get(key)
        if node is None:
            return -1
        self._remove(node)
        self._add_front(node)
        return int(node["value"])

    def put(self, key: int, value: int) -> None:
        node = self._nodes.get(key)
        if node is not None:
            node["value"] = value
            self._remove(node)
            self._add_front(node)
            return
        if len(self._nodes) >= self.capacity:
            lru = self._tail["prev"]
            self._remove(lru)
            del self._nodes[int(lru["key"])]
        node = {"key": key, "value": value, "prev": None, "next": None}
        self._nodes[key] = node
        self._add_front(node)
