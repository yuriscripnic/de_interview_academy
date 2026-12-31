import os
import tempfile
import solution

# Laziness: producing the first item must not exhaust the source.
pulled = {"n": 0}

def source():
    pulled["n"] += 1
    yield "2"
    raise AssertionError("consumer pulled beyond the first even item")

gen = solution.even_squares(source())
assert next(gen) == 4
assert pulled["n"] == 1

# Laziness over a real file: a broken line after the first even line is not reached.
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, "data.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("2\nnot-an-int\n4\n")
    gen = solution.process_file(path)
    assert next(gen) == 4
    try:
        next(gen)
        raise AssertionError("expected int parse failure")
    except ValueError:
        pass

    # Empty and whitespace-only files yield nothing.
    empty = os.path.join(tmp, "empty.txt")
    open(empty, "w").close()
    assert list(solution.process_file(empty)) == []
    blank = os.path.join(tmp, "blank.txt")
    with open(blank, "w") as f:
        f.write("   \n\n")
    assert list(solution.process_file(blank)) == []

    # Negative evens and trailing newline handling.
    neg = os.path.join(tmp, "neg.txt")
    with open(neg, "w") as f:
        f.write("-4\n-3\n0\n")
    assert list(solution.process_file(neg)) == [16, 0]
