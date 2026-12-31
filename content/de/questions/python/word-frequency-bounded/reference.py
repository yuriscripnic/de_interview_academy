import re

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def word_counts(lines):
    counts = {}
    for line in lines:
        for token in _TOKEN_RE.findall(line.lower()):
            counts[token] = counts.get(token, 0) + 1
    return counts
