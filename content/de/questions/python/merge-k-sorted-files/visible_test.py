import os
import tempfile
import solution

with tempfile.TemporaryDirectory() as tmp:
    files = []
    contents = [["apple\n", "date\n"], ["banana\n", "fig\n"], ["cherry\n"]]
    for index, lines in enumerate(contents):
        path = os.path.join(tmp, f"f{index}.txt")
        with open(path, "w", encoding="utf-8") as handle:
            handle.writelines(lines)
        files.append(path)
    expected = sorted(line.strip() for lines in contents for line in lines)
    assert list(solution.merge_sorted_files(files)) == expected
