"""题库练习：科目、题目、交卷评分。"""

import pytest

from tests.helpers.assertions import assert_ok

pytestmark = pytest.mark.api


def test_practice_categories(client):
    data = assert_ok(client.get("/api/v1/practice/categories"))
    names = {c["name"] for c in data["items"]}
    assert "行测" in names
    assert "申论" in names


def test_practice_questions_filter(client):
    data = assert_ok(
        client.get("/api/v1/practice/questions", params={"category": "xingce", "limit": 3}),
    )
    assert len(data["items"]) <= 3
    assert data["total"] >= 1


def test_practice_question_detail(client):
    listing = assert_ok(client.get("/api/v1/practice/questions", params={"limit": 1}))
    qid = listing["items"][0]["id"]
    detail = assert_ok(client.get(f"/api/v1/practice/questions/{qid}"))
    assert len(detail["options"]) >= 2
    assert detail["stem"]


def test_practice_submit_scoring(client):
    listing = assert_ok(client.get("/api/v1/practice/questions", params={"limit": 2}))
    answers = {str(q["id"]): 0 for q in listing["items"]}
    result = assert_ok(client.post("/api/v1/practice/submit", json={"answers": answers}))
    assert result["total"] == len(answers)
    assert 0 <= result["accuracy"] <= 100
