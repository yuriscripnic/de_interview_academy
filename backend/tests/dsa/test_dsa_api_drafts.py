from sqlalchemy import func, select

from app.dsa.models import (
    Attempt,
    CodeDraft,
    PlaygroundAttempt,
    PlaygroundCodeDraft,
    ProblemProgress,
)
from app.shared.db.session import session_factory


async def test_problem_code_draft_round_trip_without_recording_attempts(client, app):
    assert (
        await client.put(
            "/api/dsa/problems/pair-sum-indices/code",
            json={"code": "def pair_sum_indices(nums, target):\n    return []\n"},
        )
    ).status_code == 204
    detail = (await client.get("/api/dsa/problems/pair-sum-indices")).json()
    assert detail["draft_code"] == (
        "def pair_sum_indices(nums, target):\n    return []\n"
    )

    assert (
        await client.put(
            "/api/dsa/problems/pair-sum-indices/code",
            json={"code": "updated"},
        )
    ).status_code == 204
    assert (await client.get("/api/dsa/problems/pair-sum-indices")).json()[
        "draft_code"
    ] == "updated"

    assert (
        await client.put("/api/dsa/problems/nope/code", json={"code": "x"})
    ).status_code == 404
    assert (
        await client.put(
            "/api/dsa/problems/pair-sum-indices/code",
            json={"code": "x" * 70000},
        )
    ).status_code == 413

    async with session_factory(app.state.settings.dsa_db_path)() as session:
        attempts = (
            await session.execute(select(func.count()).select_from(Attempt))
        ).scalar_one()
        progress = (
            await session.execute(select(func.count()).select_from(ProblemProgress))
        ).scalar_one()
        drafts = (
            await session.execute(select(func.count()).select_from(CodeDraft))
        ).scalar_one()
    assert attempts == 0
    assert progress == 0
    assert drafts == 1


async def test_playground_code_draft_round_trip_without_attempts(client, app):
    path = "/api/dsa/playground/projects/route-planner/stages/bfs"
    assert (await client.put(f"{path}/code", json={"code": "saved draft"})).status_code == 204
    stage = (await client.get(path)).json()
    assert stage["last_code"] == "saved draft"

    assert (await client.put(f"{path}/code", json={"code": "newer"})).status_code == 204
    assert (await client.get(path)).json()["last_code"] == "newer"

    assert (
        await client.put(f"{path}/code", json={"code": "x" * 70000})
    ).status_code == 413
    assert (
        await client.put(
            "/api/dsa/playground/projects/route-planner/stages/nope/code",
            json={"code": "x"},
        )
    ).status_code == 404

    projects = (await client.get("/api/dsa/playground/projects")).json()
    assert projects[0]["started"] is False
    progress = (await client.get("/api/dsa/playground/progress")).json()
    assert progress["total_attempts"] == 0
    async with session_factory(app.state.settings.dsa_db_path)() as session:
        attempts = (
            await session.execute(select(func.count()).select_from(PlaygroundAttempt))
        ).scalar_one()
        drafts = (
            await session.execute(
                select(func.count()).select_from(PlaygroundCodeDraft)
            )
        ).scalar_one()
    assert attempts == 0
    assert drafts == 1


async def test_run_clears_code_draft(client, app):
    assert (
        await client.put(
            "/api/dsa/problems/pair-sum-indices/code", json={"code": "draft code"}
        )
    ).status_code == 204
    ran_code = (
        "def pair_sum_indices(nums, target):\n"
        "    seen = {}\n"
        "    for i, n in enumerate(nums):\n"
        "        if target - n in seen:\n"
        "            return [seen[target - n], i]\n"
        "        seen[n] = i\n"
        "    return []\n"
    )
    assert (
        await client.post(
            "/api/dsa/problems/pair-sum-indices/run",
            json={"code": ran_code, "mode": "submit"},
        )
    ).status_code == 200
    detail = (await client.get("/api/dsa/problems/pair-sum-indices")).json()
    assert detail["draft_code"] is None
    assert detail["last_attempt"]["code"] == ran_code


async def test_playground_run_clears_code_draft(client, app):
    path = "/api/dsa/playground/projects/route-planner/stages/bfs"
    assert (await client.put(f"{path}/code", json={"code": "draft"})).status_code == 204
    code = "def bfs(graph, start):\n    return []\n"
    assert (
        await client.post(f"{path}/run", json={"code": code, "mode": "run"})
    ).status_code == 200
    assert (await client.get(path)).json()["last_code"] == code
    async with session_factory(app.state.settings.dsa_db_path)() as session:
        drafts = (
            await session.execute(
                select(func.count()).select_from(PlaygroundCodeDraft)
            )
        ).scalar_one()
    assert drafts == 0
