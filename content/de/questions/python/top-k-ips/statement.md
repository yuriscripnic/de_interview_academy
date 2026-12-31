# Top K IPs in an Access Log

Each line in `lines` is an access-log line whose first whitespace-separated
token is the client IP address. Blank lines are ignored.

Implement `top_k_ips(lines: list[str], k: int) -> list[list]`:

- Count how many lines each IP appears on.
- Return up to `k` entries formatted as `[ip, count]`.
- Sort by count descending, then by IP ascending (lexicographic string order).
- If `k <= 0`, return `[]`.
- If fewer than `k` distinct IPs exist, return all of them.
