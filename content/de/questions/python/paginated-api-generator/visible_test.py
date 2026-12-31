import solution

pages = {1: ["a", "b"], 2: ["c"], 3: []}
calls = []
def fetch(page):
    calls.append(page)
    return pages.get(page, [])

assert list(solution.iter_pages(fetch)) == ["a", "b", "c"]
assert calls == [1, 2, 3]
