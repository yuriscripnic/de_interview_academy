`pickle.loads` can execute **arbitrary code**. A pickle is a serialized
program, not just data — unpickling runs constructors and `__reduce__`
logic, so a crafted pickle is remote code execution. Never unpickle
anything from outside your trust boundary: downloads, partner drops,
message queues, old caches. Pickle is also Python-only and
version-fragile (class renames or module moves break loads).

**JSON** parsing is data-only — no code executes — and it is
language-agnostic and human-readable, which makes it the interchange
default. Limits: only dict/list/str/num/bool/null (datetime needs ISO
strings, tuples become lists, dict keys become strings), and it is
larger/slower than binary formats.

**DE guidance:** untrusted or cross-language data → JSON (plus schema
validation); trusted high-volume internal data → Parquet/Arrow (safe,
typed, columnar); pickle only for private, throwaway local caches of
trusted objects.
