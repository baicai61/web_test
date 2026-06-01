import uuid
from datetime import datetime, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.common.deps import get_current_user_id
from app.common.response import BusinessError, ok
from app.config import settings
from app.database import get_db
from app.modules.course.models import Course
from app.modules.learning.progress import course_progress_percent
from app.modules.order.models import Order, OrderItem, Payment, UserCourseAccess
from app.modules.order.schemas import CreateOrderRequest, MockPayRequest

router = APIRouter(prefix="/orders", tags=["订单"])


def _gen_no(prefix: str) -> str:
    return f"{prefix}{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:8]}"


@router.post("")
def create_order(body: CreateOrderRequest, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    courses = db.query(Course).filter(Course.id.in_(body.course_ids), Course.status == 1).all()
    if not courses:
        raise BusinessError(404, "COURSE_NOT_FOUND")

    total = sum(c.price for c in courses)
    order = Order(
        order_no=_gen_no("ORD"),
        user_id=user_id,
        total_amount=total,
        pay_amount=total,
        status="PENDING",
        expired_at=datetime.utcnow() + timedelta(minutes=30),
    )
    db.add(order)
    db.flush()

    for course in courses:
        db.add(OrderItem(
            order_id=order.id,
            course_id=course.id,
            course_title=course.title,
            price=course.price,
        ))

    db.commit()
    db.refresh(order)
    return ok({
        "orderNo": order.order_no,
        "totalAmount": float(order.total_amount),
        "payAmount": float(order.pay_amount),
        "status": order.status,
        "expiredAt": order.expired_at.isoformat() if order.expired_at else None,
    })


@router.get("")
def list_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    query = db.query(Order).filter(Order.user_id == user_id)
    total = query.count()
    orders = query.order_by(Order.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    items = []
    for o in orders:
        order_items = db.query(OrderItem).filter(OrderItem.order_id == o.id).all()
        items.append({
            "orderNo": o.order_no,
            "payAmount": float(o.pay_amount),
            "status": o.status,
            "createdAt": o.created_at.isoformat(),
            "items": [{"courseId": i.course_id, "title": i.course_title, "price": float(i.price)} for i in order_items],
        })
    return ok({"total": total, "page": page, "pageSize": page_size, "items": items})


@router.post("/mock-pay")
def mock_pay(body: MockPayRequest, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    if not settings.mock_payment:
        raise BusinessError(400, "MOCK_PAYMENT_DISABLED")

    order = db.query(Order).filter(Order.order_no == body.order_no, Order.user_id == user_id).first()
    if not order:
        raise BusinessError(404, "ORDER_NOT_FOUND")
    if order.status != "PENDING":
        raise BusinessError(400, "ORDER_STATUS_INVALID")
    if order.expired_at and order.expired_at < datetime.utcnow():
        order.status = "CLOSED"
        db.commit()
        raise BusinessError(400, "ORDER_EXPIRED")

    order.status = "PAID"
    order.paid_at = datetime.utcnow()
    payment = Payment(
        order_id=order.id,
        payment_no=_gen_no("PAY"),
        channel="mock",
        amount=order.pay_amount,
        status="SUCCESS",
        paid_at=datetime.utcnow(),
    )
    db.add(payment)

    order_items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()
    for item in order_items:
        exists = db.query(UserCourseAccess).filter(
            UserCourseAccess.user_id == user_id,
            UserCourseAccess.course_id == item.course_id,
        ).first()
        if not exists:
            db.add(UserCourseAccess(user_id=user_id, course_id=item.course_id, order_id=order.id))

    db.commit()
    return ok({"orderNo": order.order_no, "status": order.status})


@router.get("/my-courses")
def my_courses(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    accesses = db.query(UserCourseAccess).filter(UserCourseAccess.user_id == user_id).all()
    items = []
    for access in accesses:
        course = db.query(Course).filter(Course.id == access.course_id).first()
        if course:
            items.append({
                "courseId": course.id,
                "title": course.title,
                "coverUrl": course.cover_url,
                "grantedAt": access.granted_at.isoformat(),
                "progressPercent": course_progress_percent(db, user_id, course.id),
            })
    return ok({"items": items})
