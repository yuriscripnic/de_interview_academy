import os
import tempfile
import solution

with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, "data.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("2\n3\n4\n\n6\n")
    assert list(solution.process_file(path)) == [4, 16, 36]
    assert list(solution.even_squares(["0", " -2 ", "5", "abc".replace("abc", "8\n")])) == [0, 4, 64]
