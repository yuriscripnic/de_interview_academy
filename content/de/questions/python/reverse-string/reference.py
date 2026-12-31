def reverse_string(s: str) -> str:
    chars: list[str] = []
    i = len(s) - 1
    while i >= 0:
        chars.append(s[i])
        i -= 1
    return "".join(chars)
