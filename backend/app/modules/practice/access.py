"""刷题权限：购买任意一门课程即可解锁全部题库。"""

from sqlalchemy.orm import Session

from app.common.response import BusinessError
from app.modules.order.models import UserCourseAccess


def has_practice_access(db: Session, user_id: int | None) -> bool:
    if not user_id:
        return False
    return (
        db.query(UserCourseAccess)
        .filter(UserCourseAccess.user_id == user_id)
        .first()
        is not None
    )


def purchased_course_count(db: Session, user_id: int) -> int:
    return db.query(UserCourseAccess).filter(UserCourseAccess.user_id == user_id).count()


def require_practice_access(db: Session, user_id: int | None) -> int:
    if not user_id:
        raise BusinessError(401, "AUTH_FAILED")
    if not has_practice_access(db, user_id):
        raise BusinessError(403, "PRACTICE_LOCKED")
    return user_id
