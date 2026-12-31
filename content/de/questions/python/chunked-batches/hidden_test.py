import solution

# Laziness: first batch consumes exactly 2 items from the source.
pulled = []
def source():
    for value in range(1, 100):
        pulled.append(value)
        yield value

gen = solution.chunked(source(), 3)
assert next(gen) == [1, 2, 3]
assert pulled == [1, 2, 3], pulled
assert next(gen) == [4, 5, 6]
assert pulled == [1, 2, 3, 4, 5, 6]
gen.close()

assert list(solution.chunked(range(6), 1)) == [[0], [1], [2], [3], [4], [5]]
assert list(solution.chunked(range(3), 4)) == [[0, 1, 2]]

for bad in (0, -1):
    try:
        list(solution.chunked([1], bad))
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
