async def test_tracks_include_question_counts_by_type(client):
    response = await client.get("/api/de/tracks")
    assert response.status_code == 200
    tracks = response.json()
    assert [track["slug"] for track in tracks] == ["python", "sql"]
    python = tracks[0]
    assert python["title"] == "Python"
    assert python["order"] == 1
    assert python["total_questions"] == 2
    assert python["mastered"] == 0
    assert python["solved_with_hints"] == 0
    assert python["in_progress"] == 0
    assert python["topics"][0]["slug"] == "basics"
    assert python["topics"][0]["question_count"] == 2
    sql = tracks[1]
    assert sql["total_questions"] == 1
    assert sql["topics"][0]["question_count"] == 1


async def test_track_detail_lists_questions_without_solutions(client):
    response = await client.get("/api/de/tracks/python")
    assert response.status_code == 200
    body = response.json()
    assert body["slug"] == "python"
    assert "notes" not in body or isinstance(body.get("notes"), list)
    questions = {question["slug"]: question for question in body["questions"]}
    assert set(questions) == {"sum-two", "idempotency"}
    coding = questions["sum-two"]
    assert coding["type"] == "coding"
    assert coding["engine"] == "python"
    assert coding["difficulty"] == "beginner"
    assert coding["topic"] == "basics"
    assert coding["estimated_minutes"] == 5
    assert coding["mastery_state"] == "unseen"
    assert coding["has_source"] is False
    assert "reference_code" not in coding
    assert "starter_code" not in coding
    assert "approach" not in coding
    conceptual = questions["idempotency"]
    assert conceptual["type"] == "conceptual"
    assert conceptual["engine"] is None
    assert "answer" not in conceptual
    assert "reference_code" not in conceptual


async def test_unknown_track_returns_404(client):
    response = await client.get("/api/de/tracks/nope")
    assert response.status_code == 404
