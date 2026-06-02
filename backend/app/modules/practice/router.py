from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.common.deps import get_current_user_id, get_optional_user_id
from app.common.response import BusinessError, ok
from app.database import get_db
from app.modules.practice.access import has_practice_access, purchased_course_count, require_practice_access
from app.modules.practice.catalog import MODULE_QUOTAS, PRACTICE_CATEGORIES
from app.modules.practice.data import PRACTICE_FRAMEWORK, QUESTIONS
from app.modules.practice.mock_exam import list_templates, pick_questions
from app.modules.practice.models import PracticeSession
from app.modules.practice.recommendation import recommend_questions as build_recommendations
from app.modules.practice.service import (
    dump_question_ids,
    finish_session,
    get_practice_stats,
    get_wrong_book_items,
    mark_wrong_mastered,
    parse_question_ids,
    record_answers,
)

router = APIRouter(prefix="/practice", tags=["题库练习"])


@router.get("/access")
def practice_access(
    user_id: int | None = Depends(get_optional_user_id),
    db: Session = Depends(get_db),
):
    unlocked = has_practice_access(db, user_id)
    count = purchased_course_count(db, user_id) if user_id else 0
    return ok({
        "unlocked": unlocked,
        "purchasedCourseCount": count,
        "requirement": "购买任意一门课程即可解锁全部 365 道刷题",
    })


@router.get("/categories")
def list_categories():
    return ok({"items": PRACTICE_CATEGORIES})


@router.get("/framework")
def practice_framework():
    return ok(PRACTICE_FRAMEWORK)


@router.get("/questions")
def list_questions(
    category: str | None = None,
    module: str | None = None,
    limit: int | None = Query(None, ge=1, le=100),
    user_id: int | None = Depends(get_optional_user_id),
    db: Session = Depends(get_db),
):
    require_practice_access(db, user_id)
    items = QUESTIONS
    if category:
        items = [q for q in items if q["category"] == category]
    if module:
        items = [q for q in items if q["module"] == module]
    total = len(items)
    page = items if limit is None else items[:limit]
    return ok({"total": total, "items": _brief_questions(page)})


@router.get("/questions/{question_id}")
def get_question(
    question_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    require_practice_access(db, user_id)
    q = next((x for x in QUESTIONS if x["id"] == question_id), None)
    if not q:
        raise BusinessError(404, "QUESTION_NOT_FOUND")
    return ok({
        "id": q["id"],
        "category": q["category"],
        "module": q["module"],
        "stem": q["stem"],
        "options": q["options"],
    })


@router.post("/submit")
def submit_answers(
    body: dict,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    require_practice_access(db, user_id)
    answers: dict = body.get("answers") or {}
    session_id = body.get("sessionId")
    finish = body.get("finish", False)
    duration_seconds = body.get("durationSeconds")

    session = None
    if session_id:
        session = (
            db.query(PracticeSession)
            .filter(PracticeSession.id == session_id, PracticeSession.user_id == user_id)
            .first()
        )
        if not session:
            raise BusinessError(404, "SESSION_NOT_FOUND")

    if answers:
        results, correct, total = record_answers(db, user_id, answers, session_id=session_id)
    else:
        results, correct, total = [], 0, 0

    if session and finish:
        if not answers:
            correct = int(body.get("correct", session.correct_count))
            total = int(body.get("total", session.total_questions))
        finish_session(db, session, correct, total, duration_seconds)

    if not answers and not finish:
        return ok({"total": 0, "correct": 0, "accuracy": 0, "results": [], "sessionId": session_id})

    return ok({
        "total": total,
        "correct": correct,
        "accuracy": round(correct / total * 100, 1) if total else 0,
        "results": results,
        "sessionId": session_id,
    })


def _questions_for_module(category: str, module: str) -> list[dict]:
    return [q for q in QUESTIONS if q["category"] == category and q["module"] == module]


def _brief_questions(items: list[dict]) -> list[dict]:
    return [
        {
            "id": q["id"],
            "category": q["category"],
            "module": q["module"],
            "stem": q["stem"],
            "optionCount": len(q["options"]),
        }
        for q in items
    ]


@router.post("/modules/start")
def start_module_practice(
    body: dict,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    """按模块创建练习会话，题量与配额表一致。"""
    require_practice_access(db, user_id)
    category = body.get("category")
    module = body.get("module")
    if not category or not module:
        raise BusinessError(400, "MISSING_PARAMS")

    key = (category, module)
    expected = MODULE_QUOTAS.get(key)
    if expected is None:
        raise BusinessError(404, "MODULE_NOT_FOUND")

    items = _questions_for_module(category, module)
    if len(items) != expected:
        raise BusinessError(
            500,
            f"MODULE_INCOMPLETE: {module} expected {expected}, got {len(items)}",
        )

    ids = [q["id"] for q in items]
    session = PracticeSession(
        user_id=user_id,
        mode="module",
        title=module,
        category=category,
        module=module,
        question_ids=dump_question_ids(ids),
        total_questions=len(ids),
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    return ok({
        "sessionId": session.id,
        "category": category,
        "module": module,
        "total": len(ids),
        "items": _brief_questions(items),
    })


@router.get("/recommend")
def recommend(
    count: int = Query(10, ge=1, le=50),
    strategy: str = Query("smart", pattern="^(smart|wrong_first|weak_module|unseen)$"),
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    require_practice_access(db, user_id)
    data = build_recommendations(db, user_id, count=count, strategy=strategy)
    return ok(data)


@router.get("/wrong-book")
def wrong_book(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    require_practice_access(db, user_id)
    items = get_wrong_book_items(db, user_id)
    return ok({"total": len(items), "items": items})


@router.delete("/wrong-book/{question_id}")
def remove_wrong(
    question_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    require_practice_access(db, user_id)
    if not mark_wrong_mastered(db, user_id, question_id):
        raise BusinessError(404, "WRONG_QUESTION_NOT_FOUND")
    return ok({"questionId": question_id, "mastered": True})


@router.post("/wrong-book/session")
def start_wrong_book_session(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    require_practice_access(db, user_id)
    items = get_wrong_book_items(db, user_id)
    if not items:
        raise BusinessError(400, "WRONG_BOOK_EMPTY")
    ids = [i["questionId"] for i in items]
    session = PracticeSession(
        user_id=user_id,
        mode="wrong_book",
        title="错题复习",
        question_ids=dump_question_ids(ids),
        total_questions=len(ids),
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return ok({"sessionId": session.id, "total": len(ids), "questionIds": ids})


@router.get("/stats")
def practice_stats(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    require_practice_access(db, user_id)
    return ok(get_practice_stats(db, user_id))


@router.get("/mock-exams")
def mock_exams(
    user_id: int | None = Depends(get_optional_user_id),
    db: Session = Depends(get_db),
):
    require_practice_access(db, user_id)
    return ok({"items": list_templates()})


@router.post("/mock-exams/{exam_id}/start")
def start_mock_exam(
    exam_id: str,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    require_practice_access(db, user_id)
    try:
        tpl, ids = pick_questions(exam_id)
    except ValueError:
        raise BusinessError(404, "MOCK_EXAM_NOT_FOUND")

    session = PracticeSession(
        user_id=user_id,
        mode="mock_exam",
        title=tpl["title"],
        mock_exam_id=exam_id,
        question_ids=dump_question_ids(ids),
        total_questions=len(ids),
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    brief = []
    for qid in ids:
        q = next(x for x in QUESTIONS if x["id"] == qid)
        brief.append({
            "id": qid,
            "category": q["category"],
            "module": q["module"],
            "stem": q["stem"],
            "optionCount": len(q["options"]),
        })

    return ok({
        "sessionId": session.id,
        "examId": exam_id,
        "title": tpl["title"],
        "durationMinutes": tpl["durationMinutes"],
        "total": len(ids),
        "items": brief,
    })


@router.get("/sessions/{session_id}")
def get_session(
    session_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    require_practice_access(db, user_id)
    session = (
        db.query(PracticeSession)
        .filter(PracticeSession.id == session_id, PracticeSession.user_id == user_id)
        .first()
    )
    if not session:
        raise BusinessError(404, "SESSION_NOT_FOUND")

    ids = parse_question_ids(session.question_ids)
    brief = []
    for qid in ids:
        q = next((x for x in QUESTIONS if x["id"] == qid), None)
        if q:
            brief.append({
                "id": qid,
                "category": q["category"],
                "module": q["module"],
                "stem": q["stem"],
                "optionCount": len(q["options"]),
            })

    tpl = next((t for t in list_templates() if t["id"] == session.mock_exam_id), None)
    return ok({
        "sessionId": session.id,
        "mode": session.mode,
        "title": session.title,
        "status": session.status,
        "durationMinutes": tpl["durationMinutes"] if tpl else None,
        "total": len(brief),
        "items": brief,
    })
