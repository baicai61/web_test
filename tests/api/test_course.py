"""课程浏览：列表、详情、分类筛选。"""

import pytest

from tests.helpers.assertions import assert_ok

pytestmark = pytest.mark.api


def test_list_courses(client):
    data = assert_ok(client.get("/api/v1/courses"))
    assert data["total"] >= 1
    assert len(data["items"]) >= 1


def test_list_courses_keyword(client):
    data = assert_ok(client.get("/api/v1/courses", params={"keyword": "行测"}))
    assert all("行测" in c["title"] for c in data["items"])


def test_list_courses_category(client):
    data = assert_ok(client.get("/api/v1/courses", params={"category": "申论"}))
    assert len(data["items"]) >= 1


def test_course_detail_with_chapters(client):
    data = assert_ok(client.get("/api/v1/courses/1"))
    assert data["trial_seconds"] == 300
    assert len(data["chapters"]) >= 1
    assert len(data["chapters"][0]["videos"]) >= 1


def test_course_not_found(client):
    body = client.get("/api/v1/courses/99999").json()
    assert body["code"] == 404
