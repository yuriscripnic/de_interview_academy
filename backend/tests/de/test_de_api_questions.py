from sqlalchemy import func, select

from app.de.models import Attempt, ConceptReview, Mistake, XpEvent


async def test_coding_detail_includes_starter_but_not_reference_or_approach(client):
    response = await client.get("/api/de/questions/sum-two")
    assert response.status_code == 200
    body = response.json()
    assert body["slug"] == "sum-two"
    assert body["title"] == "Sum Two"
    assert body["track"] == "python"
    assert body["type"] == "coding"
    assert body["engine"] == "python"
    assert body["function_name"] == "add"
    assert body["starter_code"].startswith("def add")
    assert body["hints_revealed"] == []
    assert body["progress"]["mastery_state"] == "unseen"
    assert body["approach_available"] is False
    assert body["last_code"] is None
    assert body["concept_review"] is None
    assert "reference_code" not in body
    assert "approach" not in body
    assert "tests" not in body
    assert "cases" not in body
    assert (await client.get("/api/de/questions/nope")).status_code == 404


async def test_conceptual_detail_omits_answer_and_engine_fields(client):
    response = await client.get("/api/de/questions/idempotency")
    assert response.status_code == 200
    body = response.json()
    assert body["type"] == "conceptual"
    assert body["engine"] is None
    assert body["function_name"] is None
    assert body["starter_code"] is None
    assert body["parameters"] == []
    assert body["statement"] == "Explain idempotency."
    assert "answer" not in body
    assert "reference_code" not in body


async def test_hint_progression_level_five_returns_reference_and_bad_order_409(client):
    assert (await client.post("/api/de/questions/sum-two/hints/2")).status_code == 409
    assert (await client.post("/api/de/questions/sum-two/hints/1")).status_code == 200
    assert (await client.post("/api/de/questions/sum-two/hints/3")).status_code == 409
    for level in range(2, 5):
        response = await client.post(f"/api/de/questions/sum-two/hints/{level}")
        assert response.status_code == 200
        assert response.json() == {"level": level, "text": f"hint {level}"}
    detail = (await client.get("/api/de/questions/sum-two")).json()
    assert [hint["level"] for hint in detail["hints_revealed"]] == [1, 2, 3, 4]
    assert detail["approach_available"] is False
    assert (await client.post("/api/de/questions/sum-two/hints/2")).status_code == 200
    reference = await client.post("/api/de/questions/sum-two/hints/5")
    assert reference.status_code == 200
    assert reference.json()["level"] == 5
    assert "def add" in reference.json()["text"]
    assert (await client.post("/api/de/questions/sum-two/hints/0")).status_code == 422
    assert (await client.post("/api/de/questions/sum-two/hints/6")).status_code == 422
    assert (await client.get("/api/de/questions/sum-two/approach")).status_code == 200
    assert (await client.get("/api/de/questions/sum-two")).json()["approach_available"] is True


async def test_conceptual_hints_endpoint_returns_409(client):
    assert (await client.post("/api/de/questions/idempotency/hints/1")).status_code == 409
    assert (await client.post("/api/de/questions/nope/hints/1")).status_code == 404


async def test_run_mode_returns_visible_cases_only_and_submit_returns_all_redacted(client):
    code = "def add(a, b):\n    return 99\n"
    run = await client.post(
        "/api/de/questions/sum-two/run", json={"code": code, "mode": "run"}
    )
    assert run.status_code == 200
    run_body = run.json()
    assert len(run_body["cases"]) == 2
    assert all(case["visible"] for case in run_body["cases"])
    assert run_body["status"] == "failed"
    assert run_body["summary"] == {
        "total": 2,
        "passed": 0,
        "failed": 2,
        "duration_ms": run_body["summary"]["duration_ms"],
    }
    assert run_body["cases"][0]["actual"] == 99
    assert run_body["cases"][0]["expected"] == 3
    assert run_body["xp_awarded"] == 0

    submit = await client.post(
        "/api/de/questions/sum-two/run", json={"code": code, "mode": "submit"}
    )
    assert submit.status_code == 200
    body = submit.json()
    assert len(body["cases"]) == 6
    assert body["summary"]["total"] == 6
    assert body["status"] == "failed"
    hidden = [case for case in body["cases"] if not case["visible"]]
    assert len(hidden) == 4
    for case in hidden:
        assert case["passed"] is False
        assert case["expected"] is None
        assert case["actual"] is None
        assert case["error_message"] is None
        assert case["traceback"] is None
    assert body["progress"]["mastery_state"] == "in_progress"
    assert body["profile"]["total_xp"] == 0


async def test_sql_question_run_end_to_end_through_api(client):
    good = await client.post(
        "/api/de/questions/sql-count/run",
        json={"code": "SELECT count(*) AS n FROM t", "mode": "run"},
    )
    assert good.status_code == 200
    body = good.json()
    assert body["status"] == "passed"
    assert len(body["cases"]) == 2
    assert all(case["passed"] for case in body["cases"])
    assert body["cases"][0]["actual"] == [[2]]
    assert body["cases"][0]["expected"] == [[2]]

    bad = await client.post(
        "/api/de/questions/sql-count/run",
        json={"code": "SELECT 999 AS n", "mode": "run"},
    )
    assert bad.status_code == 200
    bad_body = bad.json()
    assert bad_body["status"] == "failed"
    assert bad_body["cases"][0]["actual"] == [[999]]
    assert bad_body["cases"][0]["expected"] == [[2]]


async def test_oversized_code_returns_413(client):
    response = await client.post(
        "/api/de/questions/sum-two/run",
        json={"code": "x" * 70000, "mode": "run"},
    )
    assert response.status_code == 413


async def test_approach_locked_until_pass_or_hint_five(client):
    assert (await client.get("/api/de/questions/sum-two/approach")).status_code == 409
    detail = (await client.get("/api/de/questions/sum-two")).json()
    assert detail["approach_available"] is False
    passing = await client.post(
        "/api/de/questions/sum-two/run",
        json={"code": "def add(a, b):\n    return a + b\n", "mode": "submit"},
    )
    assert passing.status_code == 200
    assert passing.json()["status"] == "passed"
    assert passing.json()["xp_awarded"] == 100
    approach = await client.get("/api/de/questions/sum-two/approach")
    assert approach.status_code == 200
    assert approach.json()["approach"] == "Use the + operator."
    detail = (await client.get("/api/de/questions/sum-two")).json()
    assert detail["approach_available"] is True
    assert "approach" not in detail


async def test_approach_unlocks_after_hint_five(client):
    assert (await client.get("/api/de/questions/sum-two/approach")).status_code == 409
    for level in range(1, 6):
        assert (await client.post(f"/api/de/questions/sum-two/hints/{level}")).status_code == 200
    assert (await client.get("/api/de/questions/sum-two/approach")).status_code == 200


async def test_concept_reveal_then_rate_persists(client, app):
    assert (
        await client.post(
            "/api/de/questions/idempotency/concept/rate", json={"rating": "got-it"}
        )
    ).status_code == 409
    reveal = await client.post("/api/de/questions/idempotency/concept/reveal")
    assert reveal.status_code == 200
    body = reveal.json()
    assert body["answer"] == "Duplicates are safe."
    assert body["review"]["reveal_count"] == 1
    assert body["review"]["rating"] is None
    again = await client.post("/api/de/questions/idempotency/concept/reveal")
    assert again.json()["review"]["reveal_count"] == 2
    rated = await client.post(
        "/api/de/questions/idempotency/concept/rate", json={"rating": "got-it"}
    )
    assert rated.status_code == 200
    assert rated.json()["rating"] == "got-it"
    detail = (await client.get("/api/de/questions/idempotency")).json()
    assert detail["concept_review"]["reveal_count"] == 2
    assert detail["concept_review"]["rating"] == "got-it"
    assert (await client.post("/api/de/questions/sum-two/concept/reveal")).status_code == 409
    assert (
        await client.post(
            "/api/de/questions/sum-two/concept/rate", json={"rating": "got-it"}
        )
    ).status_code == 409
    assert (
        await client.post(
            "/api/de/questions/nope/concept/rate", json={"rating": "got-it"}
        )
    ).status_code == 404
    async with app.state.de_session_factory() as session:
        attempts = (await session.execute(select(func.count()).select_from(Attempt))).scalar_one()
        xp_events = (await session.execute(select(func.count()).select_from(XpEvent))).scalar_one()
        reviews = (await session.execute(select(func.count()).select_from(ConceptReview))).scalar_one()
    assert attempts == 0
    assert xp_events == 0
    assert reviews == 1


async def test_mistake_classification_records_attempt_and_hidden_fields_absent(client, app):
    run = await client.post(
        "/api/de/questions/sum-two/run",
        json={"code": "def add(a, b):\n    return 99\n", "mode": "submit"},
    )
    body = run.json()
    attempt_id = body["attempt_id"]
    assert body["mistake_type"] == "implementation"
    for case in body["cases"]:
        if not case["visible"]:
            assert case["expected"] is None
            assert case["actual"] is None
    response = await client.post(
        "/api/de/questions/sum-two/mistakes",
        json={"attempt_id": attempt_id, "type": "boundary", "note": "edge case"},
    )
    assert response.status_code == 200
    mistake = response.json()
    assert mistake["question_slug"] == "sum-two"
    assert mistake["attempt_id"] == attempt_id
    assert mistake["type"] == "boundary"
    assert mistake["source"] == "manual"
    assert mistake["note"] == "edge case"
    bad = await client.post(
        "/api/de/questions/sum-two/mistakes",
        json={"attempt_id": attempt_id, "type": "not-a-type"},
    )
    assert bad.status_code == 422
    assert (
        await client.post(
            "/api/de/questions/idempotency/mistakes",
            json={"attempt_id": attempt_id, "type": "boundary"},
        )
    ).status_code == 409
    async with app.state.de_session_factory() as session:
        rows = (await session.execute(select(Mistake))).scalars().all()
    assert len(rows) == 1
    assert rows[0].source == "manual"


async def test_code_draft_round_trip_without_recording_attempts(client, app):
    response = await client.put(
        "/api/de/questions/sum-two/code",
        json={"code": "def add(a, b):\n    return 0\n"},
    )
    assert response.status_code == 204
    detail = (await client.get("/api/de/questions/sum-two")).json()
    assert detail["draft_code"] == "def add(a, b):\n    return 0\n"
    assert detail["last_code"] is None

    assert (
        await client.put("/api/de/questions/sum-two/code", json={"code": "updated"})
    ).status_code == 204
    assert (await client.get("/api/de/questions/sum-two")).json()["draft_code"] == "updated"

    assert (
        await client.put("/api/de/questions/nope/code", json={"code": "x"})
    ).status_code == 404
    assert (
        await client.put("/api/de/questions/idempotency/code", json={"code": "x"})
    ).status_code == 409
    assert (
        await client.put(
            "/api/de/questions/sum-two/code", json={"code": "x" * 70000}
        )
    ).status_code == 413

    async with app.state.de_session_factory() as session:
        attempts = (
            await session.execute(select(func.count()).select_from(Attempt))
        ).scalar_one()
        xp_events = (
            await session.execute(select(func.count()).select_from(XpEvent))
        ).scalar_one()
    assert attempts == 0
    assert xp_events == 0


async def test_visible_case_output_is_returned_and_hidden_output_redacted(client):
    code = (
        "print('loading')\n\n"
        "def add(a, b):\n"
        "    print('debug', a, b)\n"
        "    return 99\n"
    )
    body = (
        await client.post(
            "/api/de/questions/sum-two/run", json={"code": code, "mode": "submit"}
        )
    ).json()
    assert body["stdout"].strip() == "loading"
    visible = [case for case in body["cases"] if case["visible"]]
    hidden = [case for case in body["cases"] if not case["visible"]]
    assert visible and all("debug" in case["stdout"] for case in visible)
    assert hidden and all(
        case["stdout"] == "" and case["stderr"] == "" for case in hidden
    )
    assert "debug" not in str(hidden)


async def test_run_clears_code_draft(client, app):
    assert (
        await client.put(
            "/api/de/questions/sum-two/code", json={"code": "draft code"}
        )
    ).status_code == 204
    ran_code = "def add(a, b):\n    return a + b\n"
    assert (
        await client.post(
            "/api/de/questions/sum-two/run",
            json={"code": ran_code, "mode": "run"},
        )
    ).status_code == 200
    detail = (await client.get("/api/de/questions/sum-two")).json()
    assert detail["draft_code"] is None
    assert detail["last_code"] == ran_code
