from decimal import Decimal

from pydantic import BaseModel


class VideoBrief(BaseModel):
    id: int
    title: str
    duration_seconds: int

    class Config:
        from_attributes = True


class ChapterDetail(BaseModel):
    id: int
    title: str
    sort_order: int
    videos: list[VideoBrief] = []

    class Config:
        from_attributes = True


class CourseListItem(BaseModel):
    id: int
    title: str
    subtitle: str | None
    cover_url: str | None
    price: Decimal
    original_price: Decimal | None
    trial_seconds: int

    class Config:
        from_attributes = True


class CourseDetail(CourseListItem):
    description: str | None
    chapters: list[ChapterDetail] = []
