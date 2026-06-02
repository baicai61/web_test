"""MVP+ 功能：错题本、推题、模考、驾驶舱。"""

import pytest

from tests.helpers.assertions import assert_ok

pytestmark = pytest.mark.api


def _unlock_practice(client, auth_headers):
    access = assert_ok(client.get("/api/v1/practice/access", headers=auth_headers))
    if access["unlocked"]:
        return
    order = assert_ok(client.post("/api/v1/orders", headers=auth_headers, json={"course_ids": [1]}))
    assert_ok(client.post("/api/v1/orders/mock-pay", headers=auth_headers, json={"order_no": order["orderNo"]}))


def test_recommend_questions(client, auth_headers):
    _unlock_practice(client, auth_headers)
    data = assert_ok(client.get("/api/v1/practice/recommend", headers=auth_headers, params={"count": 5}))
    assert data["strategy"] == "smart"
    assert "reason" in data
    assert len(data["items"]) <= 5


def test_wrong_book_after_wrong_answer(client, auth_headers):
    _unlock_practice(client, auth_headers)
    listing = assert_ok(client.get("/api/v1/practice/questions", headers=auth_headers, params={"limit": 1}))
    qid = listing["items"][0]["id"]
    assert_ok(client.post("/api/v1/practice/submit", headers=auth_headers, json={"answers": {str(qid): 99}}))
    wrong = assert_ok(client.get("/api/v1/practice/wrong-book", headers=auth_headers))
    assert wrong["total"] >= 1
    assert any(i["questionId"] == qid for i in wrong["items"])


def test_mark_wrong_mastered(client, auth_headers):
    _unlock_practice(client, auth_headers)
    listing = assert_ok(client.get("/api/v1/practice/questions", headers=auth_headers, params={"limit": 1}))
    qid = listing["items"][0]["id"]
    assert_ok(client.post("/api/v1/practice/submit", headers=auth_headers, json={"answers": {str(qid): 99}}))
    assert_ok(client.delete(f"/api/v1/practice/wrong-book/{qid}", headers=auth_headers))
    wrong = assert_ok(client.get("/api/v1/practice/wrong-book", headers=auth_headers))
    assert all(i["questionId"] != qid for i in wrong["items"])


def test_mock_exam_start_and_finish(client, auth_headers):
    _unlock_practice(client, auth_headers)
    exams = assert_ok(client.get("/api/v1/practice/mock-exams", headers=auth_headers))
    assert len(exams["items"]) >= 1
    exam_id = exams["items"][0]["id"]
    started = assert_ok(client.post(f"/api/v1/practice/mock-exams/{exam_id}/start", headers=auth_headers))
    session_id = started["sessionId"]
    assert started["total"] >= 1

    session = assert_ok(client.get(f"/api/v1/practice/sessions/{session_id}", headers=auth_headers))
    assert session["mode"] == "mock_exam"

    qid = session["items"][0]["id"]
    assert_ok(
        client.post(
            "/api/v1/practice/submit",
            headers=auth_headers,
            json={"answers": {str(qid): 0}, "sessionId": session_id},
        ),
    )
    finished = assert_ok(
        client.post(
            "/api/v1/practice/submit",
            headers=auth_headers,
            json={"sessionId": session_id, "finish": True, "correct": 0, "total": session["total"]},
        ),
    )
    assert finished["sessionId"] == session_id


def test_learning_dashboard(client, auth_headers):
    _unlock_practice(client, auth_headers)
    dash = assert_ok(client.get("/api/v1/learning/dashboard", headers=auth_headers))
    assert "video" in dash
    assert "practiceUnlocked" in dash
    assert dash["practiceUnlocked"] is True
    assert dash["practice"] is not None


def test_practice_stats(client, auth_headers):
    _unlock_practice(client, auth_headers)
    stats = assert_ok(client.get("/api/v1/practice/stats", headers=auth_headers))
    assert "totalAnswered" in stats
    assert "accuracy" in stats
