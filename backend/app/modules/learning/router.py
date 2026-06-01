from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.common.deps import get_current_user_id
from app.common.response import ok
from app.database import get_db
from app.modules.learning.models import UserVideoProgress
from app.modules.learning.progress import course_progress_percent
from app.modules.learning.schemas import ProgressUpdateRequest
from app.modules.order.models import UserCourseAccess

router = APIRouter(prefix="/learning", tags=["学习进度"])


@router.get("/summary")
def learning_summary(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    accesses = db.query(UserCourseAccess).filter(UserCourseAccess.user_id == user_id).count()
    progress_rows = db.query(UserVideoProgress).filter(UserVideoProgress.user_id == user_id).all()
    completed_videos = sum(1 for r in progress_rows if r.completed)
    study_minutes = sum(r.progress_seconds for r in progress_rows) // 60
    return ok({
        "purchasedCourses": accesses,
        "completedVideos": completed_videos,
        "studyMinutes": study_minutes,
        "streakDays": min(7, completed_videos),
    })


@router.get("/courses/{course_id}")
def course_progress(course_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    rows = db.query(UserVideoProgress).filter(
        UserVideoProgress.user_id == user_id,
        UserVideoProgress.course_id == course_id,
    ).all()
    return ok({
        "courseId": course_id,
        "progressPercent": course_progress_percent(db, user_id, course_id),
        "videos": {
            r.video_id: {
                "progressSeconds": r.progress_seconds,
                "durationSeconds": r.duration_seconds,
                "completed": r.completed,
            }
            for r in rows
        },
    })


@router.post("/progress")
def save_progress(body: ProgressUpdateRequest, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    row = db.query(UserVideoProgress).filter(
        UserVideoProgress.user_id == user_id,
        UserVideoProgress.video_id == body.video_id,
    ).first()
    completed = body.duration_seconds > 0 and body.progress_seconds >= body.duration_seconds * 0.9
    if row:
        row.progress_seconds = max(row.progress_seconds, body.progress_seconds)
        row.duration_seconds = max(row.duration_seconds, body.duration_seconds)
        row.completed = row.completed or completed
    else:
        row = UserVideoProgress(
            user_id=user_id,
            course_id=body.course_id,
            video_id=body.video_id,
            progress_seconds=body.progress_seconds,
            duration_seconds=body.duration_seconds,
            completed=completed,
        )
        db.add(row)
    db.commit()
    return ok({"videoId": body.video_id, "completed": row.completed})
