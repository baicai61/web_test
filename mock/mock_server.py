"""本地 Mock Server — 前端可独立开发，不依赖真实后端/支付/视频。"""

import uuid
from datetime import datetime, timedelta

from flask import Flask, jsonify, redirect, request

app = Flask(__name__)

MOCK_COURSES = [
    {
        "id": 1,
        "title": "2026国考行测系统班",
        "subtitle": "零基础到80+，名师全程带练",
        "cover_url": "https://picsum.photos/400/225?1",
        "price": 299.0,
        "original_price": 599.0,
        "trial_seconds": 300,
        "description": "涵盖言语、数量、判断、资料、常识五大模块",
        "chapters": [
            {"id": 1, "title": "第一章 言语理解", "videos": [
                {"id": 1, "title": "1.1 逻辑填空", "duration_seconds": 1800},
                {"id": 2, "title": "1.2 片段阅读", "duration_seconds": 2100},
            ]},
        ],
    },
    {
        "id": 2,
        "title": "2026国考申论高分班",
        "subtitle": "大作文+小题双突破",
        "cover_url": "https://picsum.photos/400/225?2",
        "price": 399.0,
        "original_price": 799.0,
        "trial_seconds": 300,
        "description": "申论全流程",
        "chapters": [],
    },
    {
        "id": 3,
        "title": "2026省考面试特训营",
        "subtitle": "结构化+无领导双轨训练",
        "cover_url": "https://picsum.photos/400/225?3",
        "price": 499.0,
        "original_price": 999.0,
        "trial_seconds": 180,
        "description": "真题模拟+1v1点评",
        "chapters": [],
    },
]

BANNERS = [
    {"id": 1, "title": "2026国考系统班上线", "imageUrl": "https://picsum.photos/1200/360?b1", "linkUrl": "/courses/1"},
    {"id": 2, "title": "申论高分班限时优惠", "imageUrl": "https://picsum.photos/1200/360?b2", "linkUrl": "/courses/2"},
]

ORDERS: dict[str, dict] = {}
PURCHASED: dict[int, set] = {}
CART: dict[int, list] = {1: []}
FAVORITES: dict[int, set] = {1: set()}


def ok(data=None, message="ok"):
    return jsonify({"code": 0, "message": message, "data": data})


def fail(code, message):
    return jsonify({"code": code, "message": message, "data": None})


def _course_brief(c):
    return {k: v for k, v in c.items() if k != "chapters"}


@app.get("/")
def root():
    return ok({
        "name": "考公在线教育 Mock Server",
        "port": 3001,
        "endpoints": ["/api/v1/auth/login", "/api/v1/courses", "/api/v1/content/home"],
        "demoAccount": {"username": "demo", "password": "123456"},
    })


@app.get("/guide")
def guide():
    return redirect("/")


@app.post("/api/v1/auth/login")
def login():
    body = request.get_json() or {}
    if body.get("username") == "demo" and body.get("password") == "123456":
        return ok({
            "access_token": "mock-token-demo",
            "token_type": "bearer",
            "user": {"id": 1, "username": "demo", "phone": "13800138000"},
        })
    return fail(401, "AUTH_FAILED")


@app.get("/api/v1/auth/me")
def me():
    return ok({"id": 1, "username": "demo", "phone": "13800138000"})


@app.get("/api/v1/content/home")
def home():
    return ok({
        "banners": BANNERS,
        "categories": [
            {"id": 1, "name": "行测", "icon": "📊"},
            {"id": 2, "name": "申论", "icon": "✍️"},
            {"id": 3, "name": "面试", "icon": "🎤"},
        ],
        "recommendedCourses": [_course_brief(c) for c in MOCK_COURSES],
    })


@app.get("/api/v1/courses")
def list_courses():
    page = int(request.args.get("page", 1))
    page_size = int(request.args.get("pageSize", 10))
    items = [_course_brief(c) for c in MOCK_COURSES]
    return ok({"total": len(items), "page": page, "pageSize": page_size, "items": items})


@app.get("/api/v1/courses/<int:course_id>")
def get_course(course_id):
    course = next((c for c in MOCK_COURSES if c["id"] == course_id), None)
    if not course:
        return fail(404, "COURSE_NOT_FOUND")
    return ok(course)


@app.get("/api/v1/courses/<int:course_id>/play-url")
def play_url(course_id):
    course = next((c for c in MOCK_COURSES if c["id"] == course_id), None)
    if not course:
        return fail(404, "COURSE_NOT_FOUND")
    play_type = request.args.get("type", "trial")
    return ok({
        "url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
        "type": play_type,
        "trialSeconds": course["trial_seconds"],
        "expiresAt": int((datetime.utcnow() + timedelta(hours=1)).timestamp()),
    })


@app.post("/api/v1/cart/items")
def add_cart():
    body = request.get_json() or {}
    course_id = body.get("course_id") or body.get("courseId")
    return ok({"courseId": course_id, "quantity": body.get("quantity", 1)})


@app.get("/api/v1/cart")
def get_cart():
    return ok({"items": [
        {"courseId": c["id"], "title": c["title"], "coverUrl": c["cover_url"], "price": c["price"], "quantity": 1}
        for c in MOCK_COURSES[:1]
    ]})


@app.post("/api/v1/favorites/<int:course_id>")
def add_favorite(course_id):
    FAVORITES.setdefault(1, set()).add(course_id)
    return ok()


@app.get("/api/v1/favorites")
def list_favorites():
    ids = FAVORITES.get(1, set())
    return ok({"items": [
        {"courseId": c["id"], "title": c["title"], "coverUrl": c["cover_url"], "price": c["price"]}
        for c in MOCK_COURSES if c["id"] in ids
    ]})


@app.post("/api/v1/pricing")
def pricing():
    body = request.get_json() or {}
    course_ids = body.get("course_ids") or body.get("courseIds") or []
    items, total = [], 0.0
    for cid in course_ids:
        course = next((c for c in MOCK_COURSES if c["id"] == cid), None)
        if course:
            items.append({"courseId": cid, "title": course["title"], "price": course["price"], "quantity": 1})
            total += course["price"]
    return ok({"totalAmount": total, "discountAmount": 0, "payAmount": total, "items": items})


@app.post("/api/v1/orders")
def create_order():
    body = request.get_json() or {}
    order_no = f"ORD{uuid.uuid4().hex[:12].upper()}"
    course_ids = body.get("course_ids") or body.get("courseIds") or []
    pay_amount = sum(c["price"] for c in MOCK_COURSES if c["id"] in course_ids)
    ORDERS[order_no] = {"courseIds": course_ids, "status": "PENDING", "payAmount": pay_amount}
    return ok({"orderNo": order_no, "payAmount": pay_amount, "status": "PENDING"})


@app.get("/api/v1/orders")
def list_orders():
    items = [{"orderNo": k, "payAmount": v["payAmount"], "status": v["status"], "items": []} for k, v in ORDERS.items()]
    return ok({"total": len(items), "page": 1, "pageSize": 10, "items": items})


@app.post("/api/v1/orders/mock-pay")
def mock_pay():
    body = request.get_json() or {}
    order_no = body.get("order_no") or body.get("orderNo")
    order = ORDERS.get(order_no)
    if not order:
        return fail(404, "ORDER_NOT_FOUND")
    order["status"] = "PAID"
    PURCHASED.setdefault(1, set()).update(order["courseIds"])
    return ok({"orderNo": order_no, "status": "PAID"})


@app.get("/api/v1/orders/my-courses")
def my_courses():
    course_ids = PURCHASED.get(1, set())
    return ok({"items": [
        {"courseId": c["id"], "title": c["title"], "coverUrl": c["cover_url"]}
        for c in MOCK_COURSES if c["id"] in course_ids
    ]})


if __name__ == "__main__":
    print("Mock Server: http://localhost:3001")
    print("API 根路径: http://localhost:3001/")
    app.run(host="0.0.0.0", port=3001, debug=True)
