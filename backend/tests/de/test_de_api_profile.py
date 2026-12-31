async def test_profile_and_dashboard_start_empty(client):
    profile = (await client.get("/api/de/profile")).json()
    assert profile == {
        "total_xp": 0,
        "level": 1,
        "xp_into_level": 0,
        "xp_for_next": 250,
        "current_streak": 0,
        "longest_streak": 0,
        "solved_count": 0,
        "mastered_count": 0,
    }
    response = await client.get("/api/de/dashboard")
    assert response.status_code == 200
    dashboard = response.json()
    assert dashboard["profile"]["total_xp"] == 0
    assert dashboard["continue_question"] is None
    assert [track["slug"] for track in dashboard["tracks"]] == ["python", "sql"]
    assert dashboard["recent_activity"] == []
    assert dashboard["concept_reviews"] == {"total": 0, "got_it": 0, "needs_review": 0}
