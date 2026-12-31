from sqlalchemy import func, select

from app.de.models import TutorMessage


class FakeProvider:
    async def stream(self, system, messages):
        yield "hello"
        yield " world"


class FailingProvider:
    async def stream(self, system, messages):
        raise RuntimeError("provider down")
        yield ""


async def test_tutor_chat_503_and_no_persisted_rows_when_disabled(client, app):
    assert (await client.get("/api/de/questions/sum-two/messages")).json() == []
    response = await client.post(
        "/api/de/questions/sum-two/messages",
        json={"message": "why?", "code": "x"},
    )
    assert response.status_code == 503
    assert response.json()["detail"] == "tutor is not configured"
    assert (await client.get("/api/de/questions/sum-two/messages")).json() == []
    unknown = await client.post(
        "/api/de/questions/nope/messages", json={"message": "hi"}
    )
    assert unknown.status_code == 404
    async with app.state.de_session_factory() as session:
        rows = (await session.execute(select(func.count()).select_from(TutorMessage))).scalar_one()
    assert rows == 0


async def test_tutor_chat_streams_and_persists_history(client, app):
    app.state.tutor_provider = FakeProvider()
    response = await client.post(
        "/api/de/questions/sum-two/messages",
        json={"message": "why?", "code": "x"},
    )
    assert response.status_code == 200
    assert '"type": "delta"' in response.text
    assert "hello" in response.text
    history = (await client.get("/api/de/questions/sum-two/messages")).json()
    assert [message["role"] for message in history] == ["user", "assistant"]
    assert history[0]["content"] == "why?"
    assert history[1]["content"] == "hello world"
    assert history[0]["id"] < history[1]["id"]
    assert (
        await client.delete("/api/de/questions/sum-two/messages")
    ).status_code == 204
    assert (await client.get("/api/de/questions/sum-two/messages")).json() == []


async def test_provider_failure_emits_sse_error(client, app):
    app.state.tutor_provider = FailingProvider()
    response = await client.post(
        "/api/de/questions/sum-two/messages",
        json={"message": "why?", "code": "x"},
    )
    assert response.status_code == 200
    assert '"type": "error"' in response.text
    assert "provider down" in response.text
