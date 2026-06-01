from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.common.deps import get_current_user_id
from app.common.response import BusinessError, ok
from app.database import get_db
from app.modules.course.models import Course
from app.modules.trade.models import CartItem, UserFavorite
from app.modules.trade.schemas import CartAddRequest, PricingRequest

router = APIRouter(tags=["交易"])


@router.post("/cart/items")
def add_to_cart(body: CartAddRequest, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.id == body.course_id, Course.status == 1).first()
    if not course:
        raise BusinessError(404, "COURSE_NOT_FOUND")
    item = db.query(CartItem).filter(CartItem.user_id == user_id, CartItem.course_id == body.course_id).first()
    if item:
        item.quantity = body.quantity
    else:
        item = CartItem(user_id=user_id, course_id=body.course_id, quantity=body.quantity)
        db.add(item)
    db.commit()
    return ok({"courseId": body.course_id, "quantity": body.quantity})


@router.get("/cart")
def get_cart(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    items = db.query(CartItem).filter(CartItem.user_id == user_id).all()
    result = []
    for item in items:
        course = db.query(Course).filter(Course.id == item.course_id).first()
        if course:
            result.append({
                "courseId": course.id,
                "title": course.title,
                "coverUrl": course.cover_url,
                "price": float(course.price),
                "quantity": item.quantity,
            })
    return ok({"items": result})


@router.delete("/cart/items/{course_id}")
def remove_from_cart(course_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    db.query(CartItem).filter(CartItem.user_id == user_id, CartItem.course_id == course_id).delete()
    db.commit()
    return ok()


@router.post("/favorites/{course_id}")
def add_favorite(course_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise BusinessError(404, "COURSE_NOT_FOUND")
    exists = db.query(UserFavorite).filter(UserFavorite.user_id == user_id, UserFavorite.course_id == course_id).first()
    if not exists:
        db.add(UserFavorite(user_id=user_id, course_id=course_id))
        db.commit()
    return ok()


@router.get("/favorites")
def list_favorites(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    favs = db.query(UserFavorite).filter(UserFavorite.user_id == user_id).all()
    items = []
    for fav in favs:
        course = db.query(Course).filter(Course.id == fav.course_id).first()
        if course:
            items.append({"courseId": course.id, "title": course.title, "coverUrl": course.cover_url, "price": float(course.price)})
    return ok({"items": items})


@router.post("/pricing")
def calculate_price(body: PricingRequest, db: Session = Depends(get_db)):
    courses = db.query(Course).filter(Course.id.in_(body.course_ids), Course.status == 1).all()
    if len(courses) != len(body.course_ids):
        raise BusinessError(404, "COURSE_NOT_FOUND")
    items = [{"courseId": c.id, "title": c.title, "price": float(c.price), "quantity": 1} for c in courses]
    total = sum(Decimal(str(i["price"])) for i in items)
    discount = Decimal("0")
    pay = total - discount
    return ok({
        "totalAmount": float(total),
        "discountAmount": float(discount),
        "payAmount": float(pay),
        "items": items,
    })
