from pathlib import Path

from app.de.content.registry import load_content

ROOT = Path(__file__).resolve().parents[3]
CONTENT = ROOT / "content" / "de"

PYTHON_SEED_SLUGS = {
    "anagrams",
    "reverse-string",
    "first-unique-char",
    "flatten-nested-list",
    "lru-cache",
    "find-duplicates",
    "lineage-affected-tables",
    "lineage-shortest-path",
}


def test_tracks_exist():
    bundle = load_content(CONTENT)
    assert set(bundle.tracks) == {"python", "sql", "pyspark", "concepts"}
    for track in bundle.tracks.values():
        assert track.title
        assert track.description
        assert track.topics
        assert 2 <= len(track.notes) <= 3


def test_python_seed_questions():
    bundle = load_content(CONTENT)
    for slug in PYTHON_SEED_SLUGS:
        assert slug in bundle.questions, slug
        question = bundle.questions[slug]
        assert question.meta.engine == "python"
        assert question.meta.type == "coding"
        assert question.meta.track == "python"
    lru = bundle.questions["lru-cache"]
    assert lru.operations
    assert not lru.cases
    for slug in PYTHON_SEED_SLUGS - {"lru-cache"}:
        question = bundle.questions[slug]
        assert question.cases, slug
        assert not question.operations, slug


SQL_SEED_SLUGS = {
    "top-earners-per-department",
    "recent-hires",
    "cumulative-salary",
    "large-departments",
    "dedup-without-distinct",
    "above-department-average",
}


def test_sql_seed_questions():
    bundle = load_content(CONTENT)
    for slug in SQL_SEED_SLUGS:
        assert slug in bundle.questions, slug
        question = bundle.questions[slug]
        assert question.meta.engine == "sql"
        assert question.meta.type == "coding"
        assert question.meta.track == "sql"
        assert question.sql_tests is not None
    sql_questions = [
        question
        for question in bundle.questions.values()
        if question.meta.engine == "sql"
    ]
    assert len(sql_questions) == 6
    coding = [
        question
        for question in bundle.questions.values()
        if question.meta.type == "coding"
    ]
    assert len(coding) == 49


TASK1_SCRIPT_SLUGS = {
    "retry-decorator",
    "db-context-manager",
    "streaming-file-pipeline",
    "producer-consumer-queue",
    "token-bucket-limiter",
    "connection-pool",
    "chunked-batches",
    "paginated-api-generator",
    "merge-k-sorted-files",
}

TASK2_SLUGS = {
    "chunked-join",
    "word-frequency-bounded",
    "top-k-ips",
    "dedupe-latest-record",
    "sessionize-events",
    "fill-missing-timestamps",
    "flatten-json-records",
    "validate-records-schema",
    "moving-average-stream",
}

TASK3_SCRIPT_SLUGS = {"asyncio-batch-fetcher", "circuit-breaker"}
TASK3_SLUGS = {
    "asyncio-batch-fetcher",
    "snapshot-diff",
    "as-of-join",
    "max-concurrent-sessions",
    "dependency-dag-toposort",
    "merge-intervals-per-key",
    "streak-detection",
    "windowed-hit-counter",
    "group-by-reshape",
    "percentile-sorted",
    "circuit-breaker",
}


def _python_coding(bundle):
    return [
        question
        for question in bundle.questions.values()
        if question.meta.type == "coding" and question.meta.engine == "python"
    ]


def test_python_content_migration_tasks_1_to_3():
    bundle = load_content(CONTENT)
    python_coding = _python_coding(bundle)
    assert len(python_coding) == 37
    for slug in TASK1_SCRIPT_SLUGS:
        question = bundle.questions[slug]
        assert question.visible_test_script and question.hidden_test_script, slug
        assert not question.cases and not question.operations, slug
        assert not (CONTENT / "questions" / "python" / slug / "tests.yaml").exists()
    for slug in TASK2_SLUGS:
        question = bundle.questions[slug]
        assert question.meta.engine == "python"
        if slug == "chunked-join":
            assert question.visible_test_script and question.hidden_test_script
        else:
            assert question.cases and len(question.cases) >= 6, slug
    for slug in TASK3_SLUGS:
        question = bundle.questions[slug]
        assert question.meta.engine == "python"
        if slug in TASK3_SCRIPT_SLUGS:
            assert question.visible_test_script and question.hidden_test_script
        elif slug == "windowed-hit-counter":
            assert question.operations and len(question.operations) >= 6
        else:
            assert question.cases and len(question.cases) >= 6, slug


PYSPARK_SEED_SLUGS = {
    "wide-narrow-aggregate",
    "key-partition-spread",
    "null-profile",
    "top-n-per-department",
    "cache-reused-summary",
    "repartition-coalesce-keys",
}


def test_pyspark_seed_questions():
    bundle = load_content(CONTENT)
    for slug in PYSPARK_SEED_SLUGS:
        assert slug in bundle.questions, slug
        question = bundle.questions[slug]
        assert question.meta.engine == "pyspark"
        assert question.meta.type == "coding"
        assert question.meta.track == "pyspark"
        assert question.spark_tests is not None
    spark_questions = [
        question
        for question in bundle.questions.values()
        if question.meta.engine == "pyspark"
    ]
    assert len(spark_questions) == 6
    coding = [
        question
        for question in bundle.questions.values()
        if question.meta.type == "coding"
    ]
    assert len(coding) == 49


CONCEPTUAL_SLUGS = {
    "mutable-default-arguments",
    "shallow-vs-deep-copy",
    "identity-vs-equality-hashable",
    "late-binding-closures",
    "gil-threading-multiprocessing-asyncio",
    "unpickling-vs-json",
    "iterable-vs-iterator",
    "generators-lazy-pipelines",
    "decorators",
    "context-managers",
    "args-kwargs",
    "eafp-vs-lbyl",
    "functools-essentials",
    "itertools-streaming",
    "collections-essentials",
    "slots",
    "descriptors-property",
    "mro-multiple-inheritance",
    "memory-management-gc",
    "type-hints-protocol",
    "free-threaded-cpython",
    "asyncio-deep-dive",
    "dataclasses-vs-pydantic",
    "modern-syntax",
    "production-error-handling",
    "profiling-leak-hunting",
    "dunder-mechanics",
    "pandas-judgment-calls",
    "delivery-semantics-idempotency",
    "sql-table-name-regex",
}


def test_conceptual_question_bank():
    bundle = load_content(CONTENT)
    conceptual = [
        question
        for question in bundle.questions.values()
        if question.meta.type == "conceptual"
    ]
    assert len(conceptual) == 30
    assert {question.meta.slug for question in conceptual} == CONCEPTUAL_SLUGS
    for question in conceptual:
        assert question.meta.track == "python", question.meta.slug
        assert question.answer and question.answer.strip(), question.meta.slug
        assert question.statement and question.statement.strip(), question.meta.slug
        assert not question.hints, question.meta.slug
        assert question.starter_code is None and question.reference_code is None
        assert question.meta.engine is None, question.meta.slug
    python_questions = [
        question
        for question in bundle.questions.values()
        if question.meta.track == "python"
    ]
    assert len(python_questions) == 67
    assert len(bundle.questions) == 79
    python_track = bundle.tracks["python"]
    assert "python-semantics" in {topic.slug for topic in python_track.topics}
    assert bundle.questions["delivery-semantics-idempotency"].meta.topic == "pipelines-and-design"
    assert bundle.questions["sql-table-name-regex"].meta.topic == "pipelines-and-design"


def test_databricks_quiz_banks():
    bundle = load_content(CONTENT)
    associate = bundle.quizzes["databricks-associate"]
    professional = bundle.quizzes["databricks-professional"]
    assert associate.track == "concepts"
    assert professional.track == "concepts"
    assert len(associate.items) >= 200
    assert len(professional.items) >= 260
    for bank in (associate, professional):
        assert all(item.community_recall for item in bank.items)
        assert all(item.source is not None for item in bank.items)
        for item in bank.items:
            assert item.source.attribution and "not official" in item.source.attribution.lower()
            assert "referralCode" not in item.prompt
            assert "Study materials from our exam preparation course" not in item.explanation
            assert "udemy.com" not in item.explanation.lower()
    ids = [item.id for item in associate.items]
    assert len(ids) == len(set(ids))
    assert ids[0].startswith("assoc-")


def test_all_coding_questions_have_hints_cases_and_approach():
    bundle = load_content(CONTENT)
    coding = [
        question
        for question in bundle.questions.values()
        if question.meta.type == "coding"
    ]
    assert len(coding) >= 8
    for question in coding:
        slug = question.meta.slug
        assert sorted(hint.level for hint in question.hints) == [1, 2, 3, 4], slug
        assert question.approach and question.approach.strip(), slug
        if question.operations:
            cases = question.operations
        elif question.cases:
            cases = question.cases
        elif question.sql_tests is not None:
            cases = question.sql_tests.cases
        elif question.spark_tests is not None:
            cases = question.spark_tests.cases
        else:
            continue
        visible = sum(1 for case in cases if case.visible)
        hidden = len(cases) - visible
        assert visible >= 2, slug
        assert hidden >= 4, slug
