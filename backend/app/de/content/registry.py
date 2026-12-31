"""Load and validate authored DE Academy content from the content tree."""

from __future__ import annotations

import json
import keyword
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from app.de.content.schema import (
    ContentBundle,
    Hint,
    OperationCase,
    Question,
    QuestionMeta,
    QuizBank,
    SparkTests,
    SqlTests,
    TestCase,
    TrackContent,
)


class ContentError(Exception):
    """Raised when a content file is missing or invalid."""


_DIFFICULTY_RANK = {"beginner": 0, "intermediate": 1, "advanced": 2}


def _load_yaml(path: Path) -> Any:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ContentError(f"{path}: cannot read file ({exc})") from exc
    try:
        raw = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise ContentError(f"{path}: invalid YAML ({exc})") from exc
    return raw


def _load_mapping(path: Path) -> dict[str, Any]:
    raw = _load_yaml(path)
    if not isinstance(raw, dict):
        raise ContentError(f"{path}: expected a mapping at the top level")
    return raw


def _load_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ContentError(f"{path}: cannot read file ({exc})") from exc


def _validate_model(model: type[Any], data: Any, where: Path, kind: str, slug: str) -> Any:
    try:
        return model.model_validate(data)
    except ValidationError as exc:
        raise ContentError(f"{where}: invalid {kind} ({exc}) (question {slug})") from exc


def _ensure_json(value: Any, where: Path, slug: str) -> None:
    try:
        json.dumps(value)
    except (TypeError, ValueError) as exc:
        raise ContentError(
            f"{where}: case values must be JSON-serializable ({exc}) (question {slug})"
        ) from exc


def _check_identifier(name: str | None, where: Path, slug: str, label: str) -> None:
    if not name or not name.isidentifier() or keyword.iskeyword(name):
        raise ContentError(
            f"{where}: {label} '{name}' is not a valid Python identifier (question {slug})"
        )


def _check_case_counts(
    cases: list[Any], where: Path, slug: str, *, label: str = "cases"
) -> None:
    visible = sum(1 for case in cases if case.visible)
    hidden = len(cases) - visible
    if visible < 2:
        raise ContentError(
            f"{where}: at least 2 visible {label} are required (question {slug})"
        )
    if hidden < 4:
        raise ContentError(
            f"{where}: at least 4 hidden {label} are required (question {slug})"
        )


def _check_hints(hints: list[Hint], where: Path, slug: str) -> None:
    if sorted(hint.level for hint in hints) != [1, 2, 3, 4]:
        raise ContentError(
            f"{where}: hint levels must be exactly 1,2,3,4 (question {slug})"
        )


def _validate_python(
    question: Question, where: Path
) -> None:
    meta = question.meta
    slug = meta.slug
    has_cases = bool(question.cases)
    has_ops = bool(question.operations)
    has_scripts = (
        question.visible_test_script is not None or question.hidden_test_script is not None
    )
    modes = sum((has_cases, has_ops, has_scripts))
    if modes != 1:
        raise ContentError(
            f"{where}: python questions need exactly one test mode: cases, operations, "
            f"or visible/hidden test scripts (question {slug})"
        )
    if question.sql_tests is not None or question.spark_tests is not None:
        raise ContentError(
            f"{where}: python questions cannot declare sql_tests or spark_tests "
            f"(question {slug})"
        )
    if has_cases:
        _check_identifier(meta.function_name, where, slug, "function_name")
        _check_case_counts(question.cases, where, slug)
        arity = len(meta.parameters)
        for case in question.cases:
            if arity and len(case.args) != arity:
                raise ContentError(
                    f"{where}: arity mismatch: expected {arity} args, case "
                    f"'{case.name}' has {len(case.args)} (question {slug})"
                )
            _ensure_json(case.args, where, slug)
            _ensure_json(case.expected, where, slug)
    elif has_ops:
        _check_identifier(meta.function_name, where, slug, "function_name")
        _check_case_counts(question.operations, where, slug, label="operation cases")
        for op_case in question.operations:
            if not op_case.ops:
                raise ContentError(
                    f"{where}: operation case '{op_case.name}' has no ops (question {slug})"
                )
            if not isinstance(op_case.ops[0], list) or not op_case.ops[0] or not isinstance(
                op_case.ops[0][0], str
            ):
                raise ContentError(
                    f"{where}: operation case '{op_case.name}' must start with "
                    f"[ClassName, *args] (question {slug})"
                )
            if len(op_case.expected) != len(op_case.ops):
                raise ContentError(
                    f"{where}: operation case '{op_case.name}' expected length "
                    f"{len(op_case.expected)} does not match ops length {len(op_case.ops)} "
                    f"(question {slug})"
                )
            if op_case.expected[0] is not None:
                raise ContentError(
                    f"{where}: operation case '{op_case.name}' first expected must be null "
                    f"(question {slug})"
                )
            _ensure_json(op_case.ops, where, slug)
            _ensure_json(op_case.expected, where, slug)
    else:
        if meta.function_name is not None:
            _check_identifier(meta.function_name, where, slug, "function_name")
        if not (question.visible_test_script or "").strip():
            raise ContentError(
                f"{where}: script mode requires a non-empty visible_test.py "
                f"(question {slug})"
            )
        if not (question.hidden_test_script or "").strip():
            raise ContentError(
                f"{where}: script mode requires a non-empty hidden_test.py "
                f"(question {slug})"
            )


def _validate_sql(question: Question, where: Path) -> None:
    slug = question.meta.slug
    if question.sql_tests is None:
        raise ContentError(f"{where}: sql questions require sql_tests (question {slug})")
    if (
        question.cases
        or question.operations
        or question.visible_test_script is not None
        or question.hidden_test_script is not None
        or question.spark_tests is not None
    ):
        raise ContentError(
            f"{where}: sql questions may only declare sql_tests (question {slug})"
        )
    tests = question.sql_tests
    _check_case_counts(tests.cases, where, slug)
    for case in tests.cases:
        if case.schema is not None and not case.schema.strip():
            raise ContentError(
                f"{where}: case '{case.name}' schema override must not be empty "
                f"(question {slug})"
            )
        _ensure_json(case.expected, where, slug)


def _validate_spark(question: Question, where: Path) -> None:
    meta = question.meta
    slug = meta.slug
    if question.spark_tests is None:
        raise ContentError(
            f"{where}: pyspark questions require spark_tests (question {slug})"
        )
    if (
        question.cases
        or question.operations
        or question.visible_test_script is not None
        or question.hidden_test_script is not None
        or question.sql_tests is not None
    ):
        raise ContentError(
            f"{where}: pyspark questions may only declare spark_tests (question {slug})"
        )
    _check_identifier(meta.function_name, where, slug, "function_name")
    tests = question.spark_tests
    _check_case_counts(tests.cases, where, slug)
    allowed_params = {
        parameter.name for parameter in meta.parameters if parameter.name != "spark"
    }
    for name, table in tests.tables.items():
        if not table.schema:
            raise ContentError(
                f"{where}: table '{name}' has an empty schema (question {slug})"
            )
        for row in table.rows:
            if len(row) != len(table.schema):
                raise ContentError(
                    f"{where}: table '{name}' row width {len(row)} does not match "
                    f"schema width {len(table.schema)} (question {slug})"
                )
            _ensure_json(row, where, slug)
    for case in tests.cases:
        unknown = set(case.call.keys()) - allowed_params
        if unknown:
            raise ContentError(
                f"{where}: case '{case.name}' call args {sorted(unknown)} are not "
                f"declared in parameters {sorted(allowed_params)} (question {slug})"
            )
        for arg in case.call.values():
            if hasattr(arg, "table") and arg.table not in tests.tables:
                raise ContentError(
                    f"{where}: case '{case.name}' references unknown table "
                    f"'{arg.table}' (question {slug})"
                )
            if hasattr(arg, "value"):
                _ensure_json(arg.value, where, slug)
        _ensure_json(case.expected, where, slug)


def _validate_conceptual(question: Question, where: Path) -> None:
    meta = question.meta
    slug = meta.slug
    if not (question.answer or "").strip():
        raise ContentError(
            f"{where}: conceptual questions require a non-empty answer.md "
            f"(question {slug})"
        )
    if (
        meta.engine is not None
        or meta.function_name is not None
        or meta.parameters
        or question.starter_code is not None
        or question.reference_code is not None
        or question.hints
        or question.cases
        or question.operations
        or question.visible_test_script is not None
        or question.hidden_test_script is not None
        or question.sql_tests is not None
        or question.spark_tests is not None
    ):
        raise ContentError(
            f"{where}: conceptual questions cannot declare engine, starter/reference, "
            f"hints, or tests (question {slug})"
        )


def _validate_coding(question: Question, where: Path) -> None:
    meta = question.meta
    slug = meta.slug
    if meta.engine is None:
        raise ContentError(f"{where}: coding questions require engine (question {slug})")
    if not (question.starter_code or "").strip():
        raise ContentError(
            f"{where}: coding questions require a non-empty starter file (question {slug})"
        )
    if not (question.reference_code or "").strip():
        raise ContentError(
            f"{where}: coding questions require a non-empty reference file (question {slug})"
        )
    _check_hints(question.hints, where, slug)
    if question.answer is not None:
        raise ContentError(
            f"{where}: coding questions cannot carry an answer.md (question {slug})"
        )
    if meta.engine == "python":
        _validate_python(question, where)
    elif meta.engine == "sql":
        _validate_sql(question, where)
    else:
        _validate_spark(question, where)


def _load_hints(folder: Path, slug: str) -> list[Hint]:
    path = folder / "hints.yaml"
    if not path.is_file():
        return []
    raw = _load_yaml(path)
    items = raw.get("hints") if isinstance(raw, dict) else None
    if not isinstance(items, list):
        raise ContentError(f"{path}: hints.yaml must contain a 'hints' list (question {slug})")
    try:
        return [Hint.model_validate(item) for item in items]
    except ValidationError as exc:
        raise ContentError(f"{path}: invalid hint ({exc}) (question {slug})") from exc


def _load_question(
    folder: Path, parent_track: str, tracks: dict[str, TrackContent]
) -> Question:
    slug = folder.name
    meta_path = folder / "meta.yaml"
    try:
        meta = QuestionMeta.model_validate(_load_mapping(meta_path))
    except ValidationError as exc:
        raise ContentError(
            f"{meta_path}: invalid question metadata ({exc}) (question {slug})"
        ) from exc
    if meta.slug != slug:
        raise ContentError(
            f"{meta_path}: slug '{meta.slug}' does not match directory '{slug}'"
        )
    if meta.track != parent_track:
        raise ContentError(
            f"{meta_path}: track '{meta.track}' does not match directory '{parent_track}' "
            f"(question {slug})"
        )
    if meta.track not in tracks:
        raise ContentError(f"{meta_path}: unknown track '{meta.track}' (question {slug})")
    topic_slugs = {topic.slug for topic in tracks[meta.track].topics}
    if meta.topic not in topic_slugs:
        raise ContentError(
            f"{meta_path}: unknown topic '{meta.topic}' for track '{meta.track}' "
            f"(question {slug})"
        )

    statement_path = folder / "statement.md"
    if not statement_path.is_file():
        raise ContentError(f"{statement_path}: statement.md is missing (question {slug})")
    statement = _load_text(statement_path)
    approach_path = folder / "approach.md"
    approach = _load_text(approach_path) if approach_path.is_file() else None

    if meta.type == "conceptual":
        forbidden = [
            name
            for name in (
                "starter.py",
                "starter.sql",
                "reference.py",
                "reference.sql",
                "hints.yaml",
                "tests.yaml",
                "visible_test.py",
                "hidden_test.py",
            )
            if (folder / name).exists()
        ]
        if forbidden:
            raise ContentError(
                f"{folder}: conceptual questions cannot carry {', '.join(forbidden)} "
                f"(question {slug})"
            )
        answer_path = folder / "answer.md"
        answer = _load_text(answer_path) if answer_path.is_file() else None
        question = Question(meta=meta, statement=statement, approach=approach, answer=answer)
        _validate_conceptual(question, folder)
        return question

    hints = _load_hints(folder, slug)
    engine = meta.engine
    starter_path = folder / ("starter.sql" if engine == "sql" else "starter.py")
    reference_path = folder / ("reference.sql" if engine == "sql" else "reference.py")
    starter_code = _load_text(starter_path) if starter_path.is_file() else None
    reference_code = _load_text(reference_path) if reference_path.is_file() else None

    cases: list[TestCase] = []
    operations: list[OperationCase] = []
    sql_tests: SqlTests | None = None
    spark_tests: SparkTests | None = None
    visible_script: str | None = None
    hidden_script: str | None = None

    tests_path = folder / "tests.yaml"
    if tests_path.is_file():
        raw = _load_yaml(tests_path)
        if engine == "sql":
            try:
                sql_tests = SqlTests.model_validate(raw)
            except ValidationError as exc:
                raise ContentError(
                    f"{tests_path}: invalid sql tests ({exc}) (question {slug})"
                ) from exc
        elif engine == "pyspark":
            try:
                spark_tests = SparkTests.model_validate(raw)
            except ValidationError as exc:
                raise ContentError(
                    f"{tests_path}: invalid spark tests ({exc}) (question {slug})"
                ) from exc
        elif engine == "python":
            if not isinstance(raw, dict):
                raise ContentError(
                    f"{tests_path}: expected a mapping with cases or operations "
                    f"(question {slug})"
                )
            has_cases_key = "cases" in raw
            has_ops_key = "operations" in raw
            if has_cases_key and has_ops_key:
                raise ContentError(
                    f"{tests_path}: python tests.yaml cannot declare both cases and "
                    f"operations (question {slug})"
                )
            try:
                if has_ops_key:
                    operations = [
                        OperationCase.model_validate(item) for item in (raw["operations"] or [])
                    ]
                elif has_cases_key:
                    cases = [TestCase.model_validate(item) for item in (raw["cases"] or [])]
                else:
                    raise ContentError(
                        f"{tests_path}: expected a 'cases' or 'operations' list "
                        f"(question {slug})"
                    )
            except ValidationError as exc:
                raise ContentError(
                    f"{tests_path}: invalid python tests ({exc}) (question {slug})"
                ) from exc

    for script_name, attr in (
        ("visible_test.py", "visible"),
        ("hidden_test.py", "hidden"),
    ):
        script_path = folder / script_name
        if script_path.is_file():
            text = _load_text(script_path)
            if attr == "visible":
                visible_script = text
            else:
                hidden_script = text

    question = Question(
        meta=meta,
        statement=statement,
        approach=approach,
        hints=sorted(hints, key=lambda hint: hint.level),
        starter_code=starter_code,
        reference_code=reference_code,
        cases=cases,
        operations=operations,
        visible_test_script=visible_script,
        hidden_test_script=hidden_script,
        sql_tests=sql_tests,
        spark_tests=spark_tests,
    )
    _validate_coding(question, folder)
    return question


def _validate_quiz_bank(bank: QuizBank, where: Path) -> None:
    if not bank.items:
        raise ContentError(f"{where}: quiz bank needs at least one item")
    seen: set[str] = set()
    for item in bank.items:
        if item.id in seen:
            raise ContentError(f"{where}: duplicate quiz item id '{item.id}'")
        seen.add(item.id)
        if len(item.options) < 2:
            raise ContentError(
                f"{where}: quiz item '{item.id}' needs at least two options"
            )
        correct = sum(1 for option in item.options if option.correct)
        if item.multi:
            if correct < 1:
                raise ContentError(
                    f"{where}: multi-select quiz item '{item.id}' needs at least one "
                    f"correct option"
                )
        elif correct != 1:
            raise ContentError(
                f"{where}: single-answer quiz item '{item.id}' needs exactly one "
                f"correct option"
            )


def load_content(content_dir: Path) -> ContentBundle:
    tracks_dir = content_dir / "tracks"
    questions_dir = content_dir / "questions"
    if not tracks_dir.is_dir():
        raise ContentError(f"{tracks_dir}: tracks directory is missing")
    if not questions_dir.is_dir():
        raise ContentError(f"{questions_dir}: questions directory is missing")

    tracks: dict[str, TrackContent] = {}
    for path in sorted(tracks_dir.glob("*.yaml")):
        try:
            track = TrackContent.model_validate(_load_mapping(path))
        except ValidationError as exc:
            raise ContentError(f"{path}: invalid track ({exc})") from exc
        if track.slug != path.stem:
            raise ContentError(
                f"{path}: slug '{track.slug}' does not match filename '{path.stem}'"
            )
        if track.slug in tracks:
            raise ContentError(f"{path}: duplicate track slug '{track.slug}'")
        topic_slugs = [topic.slug for topic in track.topics]
        if len(topic_slugs) != len(set(topic_slugs)):
            raise ContentError(f"{path}: duplicate topic slugs in track '{track.slug}'")
        tracks[track.slug] = track

    questions: dict[str, Question] = {}
    for track_dir in sorted(path for path in questions_dir.iterdir() if path.is_dir()):
        for question_dir in sorted(path for path in track_dir.iterdir() if path.is_dir()):
            question = _load_question(question_dir, track_dir.name, tracks)
            slug = question.meta.slug
            if slug in questions:
                raise ContentError(
                    f"{question_dir}: duplicate question slug '{slug}'"
                )
            questions[slug] = question

    quizzes: dict[str, QuizBank] = {}
    quizzes_dir = content_dir / "quizzes"
    if quizzes_dir.is_dir():
        for path in sorted(quizzes_dir.glob("*.yaml")):
            try:
                bank = QuizBank.model_validate(_load_mapping(path))
            except ValidationError as exc:
                raise ContentError(f"{path}: invalid quiz bank ({exc})") from exc
            if bank.slug != path.stem:
                raise ContentError(
                    f"{path}: slug '{bank.slug}' does not match filename '{path.stem}'"
                )
            if bank.slug in quizzes:
                raise ContentError(f"{path}: duplicate quiz bank slug '{bank.slug}'")
            if bank.track not in tracks:
                raise ContentError(f"{path}: unknown track '{bank.track}'")
            _validate_quiz_bank(bank, path)
            quizzes[bank.slug] = bank

    return ContentBundle(tracks=tracks, questions=questions, quizzes=quizzes)


class ContentRegistry:
    """Read-only access to validated tracks, questions, and quiz banks."""

    def __init__(self, bundle: ContentBundle) -> None:
        self._bundle = bundle

    @property
    def bundle(self) -> ContentBundle:
        return self._bundle

    def track(self, slug: str) -> TrackContent:
        return self._bundle.tracks[slug]

    def tracks(self) -> list[TrackContent]:
        return sorted(self._bundle.tracks.values(), key=lambda item: item.order)

    def question(self, slug: str) -> Question:
        return self._bundle.questions[slug]

    def questions(self, track: str | None = None) -> list[Question]:
        items = [
            question
            for question in self._bundle.questions.values()
            if track is None or question.meta.track == track
        ]
        return sorted(
            items,
            key=lambda question: (
                _DIFFICULTY_RANK.get(question.meta.difficulty, 99),
                question.meta.title,
            ),
        )

    def questions_for_track(self, track: str) -> list[Question]:
        self.track(track)
        return self.questions(track)

    def quiz_bank(self, slug: str) -> QuizBank:
        return self._bundle.quizzes[slug]

    def quiz_banks(self) -> list[QuizBank]:
        return sorted(self._bundle.quizzes.values(), key=lambda item: item.slug)
