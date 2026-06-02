"""题库练习：科目、题目、交卷评分、购课解锁。"""



import pytest



from tests.helpers.assertions import assert_ok



pytestmark = pytest.mark.api





def test_practice_categories(client):

    data = assert_ok(client.get("/api/v1/practice/categories"))

    names = {c["name"] for c in data["items"]}

    assert "测试基础" in names

    assert "技术专项" in names

    assert len(data["items"]) == 5





def test_practice_framework_mvp_365(client):

    fw = assert_ok(client.get("/api/v1/practice/framework"))

    assert fw["total"] == 365

    assert fw["targetTotal"] == 365

    assert len(fw["modules"]) == 15

    assert all(m["complete"] for m in fw["modules"])





def test_practice_access_guest_locked(client):

    data = assert_ok(client.get("/api/v1/practice/access"))

    assert data["unlocked"] is False

    assert data["purchasedCourseCount"] == 0





def test_practice_questions_requires_unlock(client, auth_headers):

    """未购课用户无法拉取题目（需先 mock-pay）。"""

    access = assert_ok(client.get("/api/v1/practice/access", headers=auth_headers))

    if access["unlocked"]:

        pytest.skip("demo 已购课，跳过未解锁场景")

    resp = client.get("/api/v1/practice/questions", headers=auth_headers, params={"limit": 1})

    body = resp.json()

    assert body["code"] == 403

    assert body["message"] == "PRACTICE_LOCKED"





def test_practice_questions_after_purchase(client, auth_headers):

    order = assert_ok(

        client.post("/api/v1/orders", headers=auth_headers, json={"course_ids": [1]}),

    )

    assert_ok(

        client.post(

            "/api/v1/orders/mock-pay",

            headers=auth_headers,

            json={"order_no": order["orderNo"]},

        ),

    )

    access = assert_ok(client.get("/api/v1/practice/access", headers=auth_headers))

    assert access["unlocked"] is True



    data = assert_ok(

        client.get(

            "/api/v1/practice/questions",

            headers=auth_headers,

            params={"category": "foundation", "limit": 3},

        ),

    )

    assert len(data["items"]) <= 3

    assert data["total"] >= 1





def test_practice_question_detail(client, auth_headers):

    access = assert_ok(client.get("/api/v1/practice/access", headers=auth_headers))

    if not access["unlocked"]:

        order = assert_ok(

            client.post("/api/v1/orders", headers=auth_headers, json={"course_ids": [1]}),

        )

        assert_ok(

            client.post(

                "/api/v1/orders/mock-pay",

                headers=auth_headers,

                json={"order_no": order["orderNo"]},

            ),

        )



    listing = assert_ok(

        client.get("/api/v1/practice/questions", headers=auth_headers, params={"limit": 1}),

    )

    qid = listing["items"][0]["id"]

    detail = assert_ok(

        client.get(f"/api/v1/practice/questions/{qid}", headers=auth_headers),

    )

    assert len(detail["options"]) >= 2

    assert detail["stem"]





def test_practice_submit_scoring(client, auth_headers):

    access = assert_ok(client.get("/api/v1/practice/access", headers=auth_headers))

    if not access["unlocked"]:

        order = assert_ok(

            client.post("/api/v1/orders", headers=auth_headers, json={"course_ids": [1]}),

        )

        assert_ok(

            client.post(

                "/api/v1/orders/mock-pay",

                headers=auth_headers,

                json={"order_no": order["orderNo"]},

            ),

        )



    listing = assert_ok(

        client.get("/api/v1/practice/questions", headers=auth_headers, params={"limit": 2}),

    )

    answers = {str(q["id"]): 0 for q in listing["items"]}

    result = assert_ok(

        client.post("/api/v1/practice/submit", headers=auth_headers, json={"answers": answers}),

    )

    assert result["total"] == len(answers)

    assert 0 <= result["accuracy"] <= 100

