"""P0 购课主流程：登录 → 下单 → Mock 支付 → 我的课程 → 全集播放。"""

import pytest

from tests.helpers.assertions import assert_ok

pytestmark = [pytest.mark.api, pytest.mark.smoke]


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_root(client):
    data = assert_ok(client.get("/"))
    assert data["docs"] == "/docs"


def test_home_content(client):
    data = assert_ok(client.get("/api/v1/content/home"))
    assert len(data["banners"]) > 0
    assert len(data["recommendedCourses"]) > 0


def test_purchase_flow(client, auth_headers):
    order = assert_ok(
        client.post("/api/v1/orders", headers=auth_headers, json={"course_ids": [1]}),
    )
    order_no = order["orderNo"]

    paid = assert_ok(
        client.post(
            "/api/v1/orders/mock-pay",
            headers=auth_headers,
            json={"order_no": order_no},
        ),
    )
    assert paid["status"] == "PAID"

    my = assert_ok(client.get("/api/v1/orders/my-courses", headers=auth_headers))
    assert any(i["courseId"] == 1 for i in my["items"])

    play = assert_ok(
        client.get("/api/v1/courses/1/play-url", headers=auth_headers, params={"type": "full"}),
    )
    assert play["type"] == "full"
    assert play["purchased"] is True
