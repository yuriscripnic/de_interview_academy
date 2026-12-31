import solution

assert list(solution.chunked([1, 2, 3, 4, 5], 2)) == [[1, 2], [3, 4], [5]]
assert list(solution.chunked([], 3)) == []
assert list(solution.chunked([1, 2, 3, 4], 2)) == [[1, 2], [3, 4]]
assert list(solution.chunked([1, 2], 5)) == [[1, 2]]
