"""交易：购物车、收藏、计价。"""

import pytest

from tests.helpers.assertions import assert_ok

pytestmark = pytest.mark.api


def test_cart_crud(client, auth_headers):
    assert_ok(client.post("/api/v1/cart/items", headers=auth_headers, json={"course_id": 3}))
    cart = assert_ok(client.get("/api/v1/cart", headers=auth_headers))
    assert any(i["courseId"] == 3 for i in cart["items"])

    assert_ok(client.delete("/api/v1/cart/items/3", headers=auth_headers))
    cart2 = assert_ok(client.get("/api/v1/cart", headers=auth_headers))
    assert not any(i["courseId"] == 3 for i in cart2["items"])


def test_favorites(client, auth_headers):
    assert_ok(client.post("/api/v1/favorites/2", headers=auth_headers))
    favs = assert_ok(client.get("/api/v1/favorites", headers=auth_headers))
    assert any(i["courseId"] == 2 for i in favs["items"])


def test_pricing(client):
    data = assert_ok(client.post("/api/v1/pricing", json={"course_ids": [1, 2]}))
    assert data["payAmount"] > 0
    assert len(data["items"]) == 2
