def top_k_ips(lines, k):
    counts = {}
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        ip = stripped.split()[0]
        counts[ip] = counts.get(ip, 0) + 1
    if k <= 0:
        return []
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [[ip, count] for ip, count in ordered[:k]]
