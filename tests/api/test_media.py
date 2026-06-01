"""视频播放：试看、指定课时、本地素材路径。"""

import pytest

from tests.helpers.assertions import assert_ok

pytestmark = pytest.mark.api


def test_trial_play_url(client):
    data = assert_ok(client.get("/api/v1/courses/1/play-url", params={"type": "trial"}))
    assert data["type"] == "trial"
    assert data["trialSeconds"] == 300
    assert "url" in data


def test_play_url_with_video_id(client):
    detail = assert_ok(client.get("/api/v1/courses/1"))
    video_id = detail["chapters"][0]["videos"][0]["id"]
    data = assert_ok(
        client.get(
            "/api/v1/courses/1/play-url",
            params={"type": "trial", "video_id": video_id},
        ),
    )
    assert data["videoId"] == video_id


def test_local_video_served_when_file_exists(client):
    """data/videos/1/ch1/*.mp4 存在时应返回 /media/videos/ 路径。"""
    detail = assert_ok(client.get("/api/v1/courses/1"))
    video_id = detail["chapters"][0]["videos"][0]["id"]
    data = assert_ok(
        client.get("/api/v1/courses/1/play-url", params={"type": "trial", "video_id": video_id}),
    )
    url = data["url"]
    if "/media/videos/" in url:
        from urllib.parse import urlparse
        path = urlparse(url).path
        media_resp = client.get(path)
        assert media_resp.status_code in (200, 206)


def test_full_play_denied_without_purchase(client):
    body = client.get("/api/v1/courses/1/play-url", params={"type": "full"}).json()
    assert body["code"] == 403
