def shortest_path(edges: list[list[str]], source: str, target: str) -> list[str] | None:
    from collections import deque

    if source == target:
        return [source]
    downstream: dict[str, list[str]] = {}
    for built_from, builds in edges:
        downstream.setdefault(built_from, []).append(builds)
    parent: dict[str, str] = {source: source}
    queue = deque([source])
    while queue and target not in parent:
        table = queue.popleft()
        for child in sorted(set(downstream.get(table, []))):
            if child not in parent:
                parent[child] = table
                queue.append(child)
    if target not in parent:
        return None
    chain: list[str] = []
    step = target
    while step != source:
        chain.append(step)
        step = parent[step]
    return [source, *reversed(chain)]
