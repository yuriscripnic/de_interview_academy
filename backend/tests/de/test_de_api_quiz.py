from sqlalchemy import func, select

from app.de.models import Attempt, XpEvent


async def test_quiz_list_and_detail_include_correct_flags_and_no_db_writes(client, app):
    response = await client.get("/api/de/quizzes")
    assert response.status_code == 200
    banks = response.json()
    assert len(banks) == 1
    assert banks[0]["slug"] == "demo-bank"
    assert banks[0]["title"] == "Demo Bank"
    assert banks[0]["track"] == "python"
    assert banks[0]["item_count"] == 2

    detail = (await client.get("/api/de/quizzes/demo-bank")).json()
    assert detail["slug"] == "demo-bank"
    items = {item["id"]: item for item in detail["items"]}
    assert items["q1"]["multi"] is False
    assert [option["correct"] for option in items["q1"]["options"]] == [True, False]
    assert items["q1"]["explanation"] == "A is right."
    assert items["q2"]["multi"] is True
    assert [option["correct"] for option in items["q2"]["options"]] == [True, False, True]
    assert (await client.get("/api/de/quizzes/nope")).status_code == 404

    async with app.state.de_session_factory() as session:
        attempts = (await session.execute(select(func.count()).select_from(Attempt))).scalar_one()
        xp_events = (await session.execute(select(func.count()).select_from(XpEvent))).scalar_one()
    assert attempts == 0
    assert xp_events == 0
