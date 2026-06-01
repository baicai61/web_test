"""学习进度：上报、课程进度、学习概览。"""

import pytest

from tests.helpers.assertions import assert_ok

pytestmark = pytest.mark.api


def test_learning_summary_requires_auth(client):
    body = client.get("/api/v1/learning/summary").json()
    assert body["code"] == 401


def test_save_and_read_progress(client, auth_headers):
    detail = assert_ok(client.get("/api/v1/courses/1"))
    video_id = detail["chapters"][0]["videos"][0]["id"]

    assert_ok(
        client.post(
            "/api/v1/learning/progress",
            headers=auth_headers,
            json={
                "video_id": video_id,
                "course_id": 1,
                "progress_seconds": 120,
                "duration_seconds": 1800,
            },
        ),
    )

    prog = assert_ok(client.get("/api/v1/learning/courses/1", headers=auth_headers))
    assert prog["progressPercent"] >= 0
    assert str(video_id) in prog["videos"] or video_id in prog["videos"]


def test_learning_summary(client, auth_headers):
    data = assert_ok(client.get("/api/v1/learning/summary", headers=auth_headers))
    assert "purchasedCourses" in data
    assert "studyMinutes" in data
