from pathlib import Path

from app.config import settings


def resolve_video_url(course_id: int, chapter_sort_order: int, video_sort_order: int = 1) -> str | None:
    """将 data/videos/{course_id}/ch{n}/ 下的视频解析为 /media/videos/... URL。"""
    folder = settings.videos_dir / str(course_id) / f"ch{chapter_sort_order}"
    if not folder.is_dir():
        return None
    files: list[Path] = []
    for pattern in ("*.mp4", "*.webm", "*.mov"):
        files.extend(folder.glob(pattern))
    files = sorted(files, key=lambda p: p.name.lower())
    if not files:
        return None
    idx = max(0, min(video_sort_order - 1, len(files) - 1))
    rel = files[idx].relative_to(settings.videos_dir)
    return f"/media/videos/{rel.as_posix()}"
