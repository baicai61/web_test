import hashlib
import time
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.common.deps import get_optional_user_id
from app.common.response import BusinessError, ok
from app.config import settings
from app.database import get_db
from app.modules.course.models import Course, CourseChapter, CourseVideo
from app.modules.learning.models import UserVideoProgress
from app.modules.media.storage import resolve_video_url
from app.modules.order.models import UserCourseAccess

router = APIRouter(prefix="/courses", tags=["视频播放"])


def _sign_url(base_url: str, expires: int) -> str:
    sign = hashlib.md5(f"{base_url}{expires}{settings.secret_key}".encode()).hexdigest()[:16]
    return f"{base_url}?{urlencode({'expires': expires, 'sign': sign})}"


def _has_access(db: Session, user_id: int | None, course_id: int) -> bool:
    if not user_id:
        return False
    return db.query(UserCourseAccess).filter(
        UserCourseAccess.user_id == user_id,
        UserCourseAccess.course_id == course_id,
    ).first() is not None


def _absolute_media_url(request: Request, path: str) -> str:
    if path.startswith("http"):
        return path
    base = str(request.base_url).rstrip("/")
    return f"{base}{path}"


@router.get("/{course_id}/play-url")
def get_play_url(
    request: Request,
    course_id: int,
    type: str = Query("trial", pattern="^(trial|full)$"),
    video_id: int | None = None,
    user_id: int | None = Depends(get_optional_user_id),
    db: Session = Depends(get_db),
):
    course = db.query(Course).filter(Course.id == course_id, Course.status == 1).first()
    if not course:
        raise BusinessError(404, "COURSE_NOT_FOUND")

    purchased = _has_access(db, user_id, course_id)
    expires = int(time.time()) + 3600

    chapter_sort = 1
    video_sort = 1
    resume_seconds = 0

    if video_id:
        video = db.query(CourseVideo).filter(CourseVideo.id == video_id).first()
        if not video:
            raise BusinessError(404, "VIDEO_NOT_FOUND")
        chapter = db.query(CourseChapter).filter(CourseChapter.id == video.chapter_id).first()
        if not chapter or chapter.course_id != course_id:
            raise BusinessError(404, "VIDEO_NOT_FOUND")
        chapter_sort = chapter.sort_order
        video_sort = video.sort_order
        if user_id:
            prog = db.query(UserVideoProgress).filter(
                UserVideoProgress.user_id == user_id,
                UserVideoProgress.video_id == video_id,
            ).first()
            if prog:
                resume_seconds = prog.progress_seconds

    local_path = resolve_video_url(course_id, chapter_sort, video_sort)
    if local_path:
        base = _absolute_media_url(request, local_path)
    else:
        base = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4"

    play_full = purchased or type == "full"
    if type == "full" and not purchased:
        raise BusinessError(403, "ACCESS_DENIED")

    payload = {
        "url": _sign_url(base, expires) if not local_path else base,
        "type": "full" if play_full else "trial",
        "expiresAt": expires,
        "purchased": purchased,
        "videoId": video_id,
        "resumeSeconds": resume_seconds,
    }
    if not play_full:
        payload["trialSeconds"] = course.trial_seconds
    return ok(payload)
