"""各模块题量：框架统计、题目列表、模块会话启动三者一致。"""

import pytest

from app.modules.practice.catalog import MODULE_QUOTAS, PRACTICE_CATEGORIES
from tests.helpers.assertions import assert_ok

pytestmark = pytest.mark.api


def _unlock_practice(client, auth_headers):
    access = assert_ok(client.get("/api/v1/practice/access", headers=auth_headers))
    if access["unlocked"]:
        return
    order = assert_ok(client.post("/api/v1/orders", headers=auth_headers, json={"course_ids": [1]}))
    assert_ok(client.post("/api/v1/orders/mock-pay", headers=auth_headers, json={"order_no": order["orderNo"]}))


@pytest.mark.parametrize(
    "category_id,module_name",
    [(cat["id"], mod) for cat in PRACTICE_CATEGORIES for mod in cat["modules"]],
)
def test_module_question_count_consistency(client, auth_headers, category_id, module_name):
    _unlock_practice(client, auth_headers)
    expected = MODULE_QUOTAS[(category_id, module_name)]

    fw = assert_ok(client.get("/api/v1/practice/framework", headers=auth_headers))
    mod_fw = next(m for m in fw["modules"] if m["module"] == module_name)
    assert mod_fw["count"] == expected, f"{module_name} framework count mismatch"
    assert mod_fw["target"] == expected

    listing = assert_ok(
        client.get(
            "/api/v1/practice/questions",
            headers=auth_headers,
            params={"category": category_id, "module": module_name},
        ),
    )
    assert listing["total"] == expected, f"{module_name} API total mismatch"
    assert len(listing["items"]) == expected, f"{module_name} API items length mismatch"

    session = assert_ok(
        client.post(
            "/api/v1/practice/modules/start",
            headers=auth_headers,
            json={"category": category_id, "module": module_name},
        ),
    )
    assert session["total"] == expected, f"{module_name} session total mismatch"
    assert len(session["items"]) == expected, f"{module_name} session items mismatch"

    loaded = assert_ok(client.get(f"/api/v1/practice/sessions/{session['sessionId']}", headers=auth_headers))
    assert loaded["total"] == expected
    assert len(loaded["items"]) == expected
