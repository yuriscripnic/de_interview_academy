## Key idea

Stream lines and count in a `dict`/`Counter`: O(vocabulary) memory, not
O(total tokens), so it works on a large log when the vocabulary is bounded.

## If the vocabulary is unbounded

Split-count-merge: partition by `hash(token) % shards`, count each shard, then
merge counts. For fixed-memory approximate counts use a Count-Min sketch and
state the exact-vs-approximate trade-off.

## Tokenization rule

The statement pins regex tokenization `[a-z0-9]+` after lowercasing; that makes
handling of punctuation, hyphens, apostrophes, and underscores deterministic.
