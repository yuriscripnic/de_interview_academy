import os
import tempfile
import solution

with tempfile.TemporaryDirectory() as tmp:
    def write(name, lines):
        path = os.path.join(tmp, name)
        with open(path, "w", encoding="utf-8") as handle:
            handle.writelines(lines)
        return path

    # Empty inputs and duplicates preserve multiplicity.
    empty = write("empty.txt", [])
    a = write("a.txt", ["b\n", "b\n", "z\n"])
    b = write("b.txt", ["a\n", "b\n"])
    assert list(solution.merge_sorted_files([])) == []
    assert list(solution.merge_sorted_files([empty])) == []
    assert list(solution.merge_sorted_files([a, b])) == ["a", "b", "b", "b", "z"]
    # Lexicographic string order, not numeric.
    nums = write("nums.txt", ["10\n", "2\n", "9\n"])
    assert list(solution.merge_sorted_files([nums])) == ["10", "2", "9"]

    # Generator is lazy and closes files when closed early.
    gen = solution.merge_sorted_files([a, b])
    assert next(gen) == "a"
    gen.close()
