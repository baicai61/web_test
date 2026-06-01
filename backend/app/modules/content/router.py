from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.common.response import ok
from app.database import get_db
from app.modules.course.models import Course
from app.modules.course.schemas import CourseListItem

router = APIRouter(prefix="/content", tags=["内容运营"])

BANNERS = [
    {
        "id": 1,
        "title": "2026国考系统班上线",
        "imageUrl": "https://picsum.photos/1200/360?banner1",
        "linkUrl": "/courses/1",
    },
    {
        "id": 2,
        "title": "申论高分班限时优惠",
        "imageUrl": "https://picsum.photos/1200/360?banner2",
        "linkUrl": "/courses/2",
    },
]

CATEGORIES = [
    {"id": 1, "name": "行测", "icon": "📊"},
    {"id": 2, "name": "申论", "icon": "✍️"},
    {"id": 3, "name": "面试", "icon": "🎤"},
    {"id": 4, "name": "公基", "icon": "📚"},
]


@router.get("/home")
def home(db: Session = Depends(get_db)):
    courses = db.query(Course).filter(Course.status == 1).order_by(Course.id.desc()).limit(6).all()
    return ok({
        "banners": BANNERS,
        "categories": CATEGORIES,
        "recommendedCourses": [CourseListItem.model_validate(c).model_dump() for c in courses],
    })
