# Bounded Word Frequency Count

Implement `word_counts(lines: list[str]) -> dict[str, int]`.

- Lowercase each line.
- Extract tokens as maximal runs of ASCII lowercase letters and digits
  matching `[a-z0-9]+`; every other character (spaces, punctuation, underscores,
  non-ASCII letters) is a separator.
- Count occurrences of each token across all lines and return a dict mapping
  token to count.
- If there are no tokens, return `{}`.
