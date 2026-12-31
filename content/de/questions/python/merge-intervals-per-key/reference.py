def merge_intervals(spans):
    ordered = sorted(spans, key=lambda span: (span[0], span[1], span[2]))
    merged = []
    for key, start, end in ordered:
        if merged and merged[-1][0] == key and start <= merged[-1][2]:
            if end > merged[-1][2]:
                merged[-1][2] = end
        else:
            merged.append([key, start, end])
    return merged
