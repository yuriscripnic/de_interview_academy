import heapq


def topo_sort(nodes, edges):
    node_set = set(nodes)
    adjacency = {node: set() for node in nodes}
    indegree = {node: 0 for node in nodes}
    for source, target in edges:
        if source not in node_set or target not in node_set:
            return None
        if target not in adjacency[source]:
            adjacency[source].add(target)
            indegree[target] += 1
    heap = [node for node in nodes if indegree[node] == 0]
    heapq.heapify(heap)
    order = []
    while heap:
        node = heapq.heappop(heap)
        order.append(node)
        for neighbor in adjacency[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heapq.heappush(heap, neighbor)
    if len(order) != len(nodes):
        return None
    return order
