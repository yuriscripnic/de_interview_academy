def read_lines(path):
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            yield line


def even_squares(lines):
    for line in lines:
        text = line.strip()
        if not text:
            continue
        value = int(text)
        if value % 2 == 0:
            yield value * value


def process_file(path):
    return even_squares(read_lines(path))
