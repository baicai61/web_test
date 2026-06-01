from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.common.response import BusinessError, ok
from app.database import get_db
from app.modules.course.models import Course
from app.modules.course.schemas import CourseListItem

router = APIRouter(prefix="/courses", tags=["管理后台-课程"])


@router.get("")
def admin_list_courses(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    status: int | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Course)
    if status is not None:
        query = query.filter(Course.status == status)
    total = query.count()
    items = query.order_by(Course.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return ok({
        "total": total,
        "page": page,
        "pageSize": page_size,
        "items": [CourseListItem.model_validate(c).model_dump() for c in items],
    })


@router.put("/{course_id}/status")
def update_course_status(course_id: int, status: int = Query(..., ge=0, le=1), db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise BusinessError(404, "COURSE_NOT_FOUND")
    course.status = status
    db.commit()
    return ok({"id": course.id, "status": course.status})
