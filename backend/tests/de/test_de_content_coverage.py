"""Coverage audit for every item in study_DE_interviews/questions/*.md."""

from pathlib import Path

from app.de.content.registry import load_content

ROOT = Path(__file__).resolve().parents[3]
CONTENT = ROOT / "content" / "de"

PYTHON_ITEMS = {
    1: "anagrams",
    2: "reverse-string",
    3: "first-unique-char",
    4: "flatten-nested-list",
    5: "lru-cache",
    6: "find-duplicates",
    7: "retry-decorator",
    8: "db-context-manager",
    9: "streaming-file-pipeline",
    10: "producer-consumer-queue",
    11: "token-bucket-limiter",
    12: "connection-pool",
    13: "chunked-batches",
    14: "paginated-api-generator",
    15: "merge-k-sorted-files",
    16: "chunked-join",
    17: "word-frequency-bounded",
    18: "top-k-ips",
    19: "dedupe-latest-record",
    20: "sessionize-events",
    21: "fill-missing-timestamps",
    22: "flatten-json-records",
    23: "validate-records-schema",
    24: "moving-average-stream",
    25: "delivery-semantics-idempotency",
    26: "asyncio-batch-fetcher",
    27: "snapshot-diff",
    28: "as-of-join",
    29: "max-concurrent-sessions",
    30: "dependency-dag-toposort",
    31: "merge-intervals-per-key",
    32: "sql-table-name-regex",
    33: "streak-detection",
    34: "windowed-hit-counter",
    35: "group-by-reshape",
    36: "percentile-sorted",
    37: "circuit-breaker",
    38: "lineage-affected-tables",
    39: "lineage-shortest-path",
}

SQL_ITEMS = {
    1: "top-earners-per-department",
    2: "recent-hires",
    3: "cumulative-salary",
    4: "large-departments",
    5: "dedup-without-distinct",
    6: "above-department-average",
}

PYSPARK_ITEMS = {
    1: "wide-narrow-aggregate",
    2: "key-partition-spread",
    3: "null-profile",
    4: "top-n-per-department",
    5: "cache-reused-summary",
    6: "repartition-coalesce-keys",
}


def test_every_seed_list_item_maps_to_existing_content():
    bundle = load_content(CONTENT)
    assert set(PYTHON_ITEMS) == set(range(1, 40))
    assert set(SQL_ITEMS) == set(range(1, 7))
    assert set(PYSPARK_ITEMS) == set(range(1, 7))
    for mapping in (PYTHON_ITEMS, SQL_ITEMS, PYSPARK_ITEMS):
        slugs = list(mapping.values())
        assert len(slugs) == len(set(slugs)), "duplicate mapped slug"
        for slug in slugs:
            assert slug in bundle.questions, slug

    coding = [q for q in bundle.questions.values() if q.meta.type == "coding"]
    conceptual = [q for q in bundle.questions.values() if q.meta.type == "conceptual"]
    assert len(coding) == 49
    assert sum(1 for q in coding if q.meta.engine == "python") == 37
    assert sum(1 for q in coding if q.meta.engine == "sql") == 6
    assert sum(1 for q in coding if q.meta.engine == "pyspark") == 6
    assert len(conceptual) == 30
    assert len(bundle.questions) == 79
    assert set(bundle.tracks) == {"python", "sql", "pyspark", "concepts"}
    assert len(bundle.quizzes) == 2
    assert len(bundle.quizzes["databricks-associate"].items) >= 200
    assert len(bundle.quizzes["databricks-professional"].items) >= 260

    for number in (25, 32):
        slug = PYTHON_ITEMS[number]
        assert bundle.questions[slug].meta.type == "conceptual"
    for number, slug in PYTHON_ITEMS.items():
        if number not in (25, 32):
            assert bundle.questions[slug].meta.type == "coding"
            assert bundle.questions[slug].meta.engine == "python"
    for slug in SQL_ITEMS.values():
        assert bundle.questions[slug].meta.engine == "sql"
    for slug in PYSPARK_ITEMS.values():
        assert bundle.questions[slug].meta.engine == "pyspark"
