from sqlalchemy.orm import Session

from app.modules.course.models import CourseChapter, CourseVideo
from app.modules.learning.models import UserVideoProgress


def course_progress_percent(db: Session, user_id: int, course_id: int) -> int:
    video_ids = [
        v.id
        for ch in db.query(CourseChapter).filter(CourseChapter.course_id == course_id).all()
        for v in db.query(CourseVideo).filter(CourseVideo.chapter_id == ch.id).all()
    ]
    if not video_ids:
        return 0
    rows = db.query(UserVideoProgress).filter(
        UserVideoProgress.user_id == user_id,
        UserVideoProgress.video_id.in_(video_ids),
    ).all()
    if not rows:
        return 0
    completed = sum(
        1 for r in rows
        if r.completed or (r.duration_seconds and r.progress_seconds >= r.duration_seconds * 0.9)
    )
    partial = sum(
        min(1.0, r.progress_seconds / r.duration_seconds) if r.duration_seconds else 0
        for r in rows if not r.completed
    )
    score = (completed + partial) / len(video_ids)
    return min(100, int(score * 100))
