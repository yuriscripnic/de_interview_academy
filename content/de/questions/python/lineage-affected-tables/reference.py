def affected_tables(edges: list[list[str]], seed: str) -> list[str]:
    downstream: dict[str, list[str]] = {}
    for built_from, builds in edges:
        downstream.setdefault(built_from, []).append(builds)
    affected: set[str] = set()
    stack = [seed]
    while stack:
        table = stack.pop()
        if table in affected:
            continue
        affected.add(table)
        for child in reversed(downstream.get(table, [])):
            if child not in affected:
                stack.append(child)
    return sorted(affected)
