from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    from app.modules.user import models as user_models  # noqa: F401
    from app.modules.course import models as course_models  # noqa: F401
    from app.modules.trade import models as trade_models  # noqa: F401
    from app.modules.order import models as order_models  # noqa: F401
    from app.modules.learning import models as learning_models  # noqa: F401
    from app.modules.practice import models as practice_models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    _seed_data()
    _ensure_course_catalog()
    _ensure_demo_practice_access()


def _ensure_course_catalog():
    """为缺少章节的课程补全目录（已有数据库也会执行）。"""
    from app.modules.course.models import Course, CourseChapter, CourseVideo

    catalog_by_course = {
        2: [
            ("第一章 归纳概括", 1, [("1.1 要点提炼", 1500, 1), ("1.2 综合归纳", 1800, 2)]),
            ("第二章 申发论述", 2, [("2.1 立意与结构", 2100, 1), ("2.2 范文精讲", 2400, 2)]),
        ],
        3: [
            ("第一章 结构化面试", 1, [("1.1 综合分析", 1200, 1), ("1.2 组织管理", 1500, 2)]),
            ("第二章 无领导小组", 2, [("2.1 讨论技巧", 1800, 1)]),
        ],
    }

    db = SessionLocal()
    try:
        for course in db.query(Course).all():
            if db.query(CourseChapter).filter(CourseChapter.course_id == course.id).count() > 0:
                continue
            templates = catalog_by_course.get(course.id)
            if not templates:
                continue
            for ch_title, sort_order, videos in templates:
                chapter = CourseChapter(course_id=course.id, title=ch_title, sort_order=sort_order)
                db.add(chapter)
                db.flush()
                for v_title, duration, v_sort in videos:
                    db.add(CourseVideo(
                        chapter_id=chapter.id,
                        title=v_title,
                        oss_key=f"{course.id}/ch{sort_order}/v{v_sort}.mp4",
                        duration_seconds=duration,
                        sort_order=v_sort,
                    ))
        db.commit()
    finally:
        db.close()


def _ensure_demo_practice_access():
    """演示账号 demo 默认开通一门课，便于体验刷题（购买任意课即解锁全部题库）。"""
    from app.modules.course.models import Course
    from app.modules.order.models import UserCourseAccess
    from app.modules.user.models import User

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == "demo").first()
        if not user:
            return
        if db.query(UserCourseAccess).filter(UserCourseAccess.user_id == user.id).first():
            return
        course = db.query(Course).order_by(Course.id).first()
        if not course:
            return
        db.add(UserCourseAccess(user_id=user.id, course_id=course.id, order_id=None))
        db.commit()
    finally:
        db.close()


def _seed_data():
    from app.common.security import hash_password
    from app.modules.course.models import Course, CourseChapter, CourseVideo
    from app.modules.user.models import User

    db = SessionLocal()
    try:
        if db.query(User).first():
            return
        user = User(username="demo", password_hash=hash_password("123456"), phone="13800138000")
        db.add(user)
        db.flush()

        courses = [
            Course(
                title="2026国考行测系统班",
                subtitle="零基础到80+，名师全程带练",
                cover_url="https://picsum.photos/400/225?1",
                price=299.00,
                original_price=599.00,
                trial_seconds=300,
                description="涵盖言语、数量、判断、资料、常识五大模块",
            ),
            Course(
                title="2026国考申论高分班",
                subtitle="大作文+小题双突破",
                cover_url="https://picsum.photos/400/225?2",
                price=399.00,
                original_price=799.00,
                trial_seconds=300,
                description="申论审题、归纳、对策、公文、大作文全流程",
            ),
            Course(
                title="2026省考面试特训营",
                subtitle="结构化+无领导双轨训练",
                cover_url="https://picsum.photos/400/225?3",
                price=499.00,
                original_price=999.00,
                trial_seconds=180,
                description="真题模拟+1v1点评",
            ),
        ]
        db.add_all(courses)
        db.flush()

        ch1 = CourseChapter(course_id=courses[0].id, title="第一章 言语理解与表达", sort_order=1)
        ch2 = CourseChapter(course_id=courses[0].id, title="第二章 数量关系", sort_order=2)
        db.add_all([ch1, ch2])
        db.flush()

        db.add_all([
            CourseVideo(chapter_id=ch1.id, title="1.1 逻辑填空技巧", oss_key="videos/course1/ch1/v1.mp4", duration_seconds=1800, sort_order=1),
            CourseVideo(chapter_id=ch1.id, title="1.2 片段阅读速解", oss_key="videos/course1/ch1/v2.mp4", duration_seconds=2100, sort_order=2),
            CourseVideo(chapter_id=ch2.id, title="2.1 工程问题", oss_key="videos/course1/ch2/v1.mp4", duration_seconds=2400, sort_order=1),
        ])
        db.commit()
    finally:
        db.close()
