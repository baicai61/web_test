"""统一 API 响应断言。"""


def assert_ok(resp, *, status_code: int = 200):
    assert resp.status_code == status_code, resp.text
    body = resp.json()
    assert body["code"] == 0, body
    return body["data"]
