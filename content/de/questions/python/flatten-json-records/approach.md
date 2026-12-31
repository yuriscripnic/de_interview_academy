## Key idea

Recursively flatten with a dotted prefix: dict children append `key`, list
children containing containers append index, and everything else becomes a leaf.
This is how schema-on-read engines flatten JSON into columns.

## Rules worth pinning

List-of-scalars vs list-of-containers is ambiguous unless pinned; keeping
scalar lists as leaves avoids exploding arrays of primitives, while indexing
lists of records gives stable column paths. Empty dicts/lists need an explicit
rule too — here both stay as leaves.

## Schema inference follow-up

Union the flattened paths and observed types across records; a path with mixed
types or missing in some records becomes nullable/variant. That is the schema
inference half of the interview question.
