`@dataclass` generates `__init__`/`__repr__`/`__eq__` — structure only, **no
runtime validation**: a wrong-typed field is accepted silently. **Pydantic**
(models or `TypeAdapter`) parses and validates at construction — coerces,
rejects, and reports precise errors — and emits JSON Schema.

**Rule:** internal plumbing → dataclasses (fast, stdlib); boundaries where
untrusted data enters (API payloads, partner files, config) → Pydantic or
Pandera-style schema checks. A senior answer frames it as *where the trust
boundary is*, not as a library preference. Note the Q3 gotcha: `eq=True`
without `frozen=True` makes dataclass instances unhashable.
