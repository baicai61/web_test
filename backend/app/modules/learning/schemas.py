from pydantic import BaseModel, Field


class ProgressUpdateRequest(BaseModel):
    video_id: int
    course_id: int
    progress_seconds: int = Field(ge=0)
    duration_seconds: int = Field(ge=0, default=0)
