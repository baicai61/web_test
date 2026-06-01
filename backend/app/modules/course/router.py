from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.common.response import BusinessError, ok
from app.database import get_db
from app.modules.course.models import Course, CourseChapter, CourseVideo
from app.modules.course.schemas import CourseDetail, CourseListItem

router = APIRouter(prefix="/courses", tags=["课程"])


@router.get("")
def list_courses(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    keyword: str | None = None,
    category: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Course).filter(Course.status == 1)
    if keyword:
        query = query.filter(Course.title.contains(keyword))
    if category and category != "全部":
        query = query.filter(or_(Course.title.contains(category), Course.subtitle.contains(category)))
    total = query.count()
    items = query.order_by(Course.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return ok({
        "total": total,
        "page": page,
        "pageSize": page_size,
        "items": [CourseListItem.model_validate(c).model_dump() for c in items],
    })


@router.get("/{course_id}")
def get_course(course_id: int, db: Session = Depends(get_db)):
    course = (
        db.query(Course)
        .options(joinedload(Course.chapters).joinedload(CourseChapter.videos))
        .filter(Course.id == course_id, Course.status == 1)
        .first()
    )
    if not course:
        raise BusinessError(404, "COURSE_NOT_FOUND")
    return ok(CourseDetail.model_validate(course).model_dump())
