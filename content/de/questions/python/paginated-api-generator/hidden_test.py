import solution

# Laziness: fetching page 2 waits until page 1 is consumed.
pages = {1: [1, 2], 2: [3, 4], 3: []}
calls = []
def fetch(page):
    calls.append(page)
    return pages.get(page, [])

gen = solution.iter_pages(fetch)
assert calls == []
assert next(gen) == 1
assert calls == [1]
assert next(gen) == 2
assert calls == [1]
assert next(gen) == 3
assert calls == [1, 2]

# Empty first page requests only page 1.
empty_calls = []
def empty_fetch(page):
    empty_calls.append(page)
    return []
assert list(solution.iter_pages(empty_fetch)) == []
assert empty_calls == [1]

# Duplicates across pages are preserved in order.
def dup_fetch(page):
    return {1: ["x", "x"], 2: ["x"], 3: []}[page]
assert list(solution.iter_pages(dup_fetch)) == ["x", "x", "x"]

# Error surfaces only when reached.
seen = []
def failing(page):
    seen.append(page)
    if page == 1:
        return ["a"]
    raise RuntimeError("api down")
gen = solution.iter_pages(failing)
assert next(gen) == "a"
try:
    next(gen)
    raise AssertionError("expected RuntimeError")
except RuntimeError:
    pass
