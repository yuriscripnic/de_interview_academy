from sqlalchemy import func, select

from app.de.models import Attempt


class FakeProvider:
    async def stream(self, system, messages):
        if "interview report" in system.lower():
            yield "Verdict: Solid\n\n## What went well\nClear approach."
        else:
            yield "What is your approach?"


async def create_session(client, **overrides):
    payload = {"track": "python", "difficulty": "beginner"}
    payload.update(overrides)
    response = await client.post("/api/de/interview/sessions", json=payload)
    assert response.status_code == 200, response.text
    return response.json()


async def test_create_session_hides_details(client):
    body = await create_session(client)
    assert set(body) == {
        "session_id", "question", "track", "difficulty",
        "time_limit_s", "started_at", "status",
    }
    assert body["status"] == "active"
    assert body["track"] == "python"
    assert body["difficulty"] == "beginner"
    assert set(body["question"]) == {
        "slug", "title", "statement", "engine", "starter_code", "difficulty"
    }
    assert body["question"]["slug"] == "sum-two"
    assert body["question"]["engine"] == "python"
    text = str(body)
    assert "hint 1" not in text
    assert "return a + b" not in text
    assert "Use the + operator." not in text


async def test_get_session_returns_messages_and_unknown_is_404(client):
    created = await create_session(client)
    detail = await client.get(f"/api/de/interview/sessions/{created['session_id']}")
    assert detail.status_code == 200
    body = detail.json()
    assert body["session_id"] == created["session_id"]
    assert [message["role"] for message in body["messages"]] == ["assistant"]
    assert body["report"] is None
    assert (await client.get("/api/de/interview/sessions/999")).status_code == 404
    assert (await client.post("/api/de/interview/sessions", json={"track": "nope"})).status_code in {400, 422}


async def test_chat_streams_and_persists(app, client):
    created = await create_session(client)
    app.state.tutor_provider = FakeProvider()
    response = await client.post(
        f"/api/de/interview/sessions/{created['session_id']}/chat",
        json={"message": "My approach is a hash map.", "code": "x"},
    )
    assert response.status_code == 200
    assert "What is your approach?" in response.text
    detail = (
        await client.get(f"/api/de/interview/sessions/{created['session_id']}")
    ).json()
    assert [message["role"] for message in detail["messages"]] == [
        "assistant", "user", "assistant"
    ]


async def test_finish_returns_report_and_replays(client, app):
    created = await create_session(client)
    app.state.tutor_provider = FakeProvider()
    response = await client.post(
        f"/api/de/interview/sessions/{created['session_id']}/finish",
        json={"code": "x"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "finished"
    assert body["verdict"] == "solid"
    assert "Verdict: Solid" in body["report"]
    detail = (
        await client.get(f"/api/de/interview/sessions/{created['session_id']}")
    ).json()
    assert detail["status"] == "finished"
    assert detail["verdict"] == "solid"
    assert detail["report"] == body["report"]
    replay = await client.post(
        f"/api/de/interview/sessions/{created['session_id']}/finish",
        json={"code": "x"},
    )
    assert replay.status_code == 200
    assert replay.json() == body


async def test_finish_without_provider_falls_back(client):
    created = await create_session(client)
    response = await client.post(
        f"/api/de/interview/sessions/{created['session_id']}/finish"
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "finished"
    assert body["verdict"] in {"solid", "needs_work"}
    assert "Verdict:" in body["report"]


async def test_chat_after_finish_conflicts(client):
    created = await create_session(client)
    await client.post(f"/api/de/interview/sessions/{created['session_id']}/finish")
    response = await client.post(
        f"/api/de/interview/sessions/{created['session_id']}/chat",
        json={"message": "again", "code": "x"},
    )
    assert response.status_code == 409


async def test_chat_requires_provider(client):
    created = await create_session(client)
    response = await client.post(
        f"/api/de/interview/sessions/{created['session_id']}/chat",
        json={"message": "hi", "code": "x"},
    )
    assert response.status_code == 503


async def test_unknown_session_is_404(client):
    assert (await client.get("/api/de/interview/sessions/999")).status_code == 404
    assert (
        await client.post("/api/de/interview/sessions/999/chat", json={"message": "hi"})
    ).status_code == 404
    assert (await client.post("/api/de/interview/sessions/999/finish")).status_code == 404


async def test_interview_submissions_count_as_normal_attempts(client, app):
    created = await create_session(client)
    slug = created["question"]["slug"]
    run = await client.post(
        f"/api/de/questions/{slug}/run",
        json={"code": "def add(a, b):\n    return a + b\n", "mode": "submit"},
    )
    assert run.status_code == 200
    assert run.json()["status"] == "passed"
    async with app.state.de_session_factory() as session:
        attempts = (
            await session.execute(select(func.count()).select_from(Attempt))
        ).scalar_one()
    assert attempts == 1
    profile = (await client.get("/api/de/profile")).json()
    assert profile["solved_count"] == 1
    assert profile["total_xp"] == 100
    finish = await client.post(f"/api/de/interview/sessions/{created['session_id']}/finish")
    assert finish.json()["verdict"] == "solid"
