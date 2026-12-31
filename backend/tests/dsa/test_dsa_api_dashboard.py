async def test_dashboard_starts_empty(client):
    body = (await client.get("/api/dsa/dashboard")).json()
    assert body["profile"]["total_xp"] == 0
    assert len(body["patterns"]) == 6
    assert "continue_problem" in body and "weakest_pattern" in body
