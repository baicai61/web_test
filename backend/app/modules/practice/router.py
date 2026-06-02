from fastapi import APIRouter, Depends, Query

from sqlalchemy.orm import Session



from app.common.deps import get_current_user_id, get_optional_user_id

from app.common.response import ok

from app.database import get_db

from app.modules.practice.access import has_practice_access, purchased_course_count, require_practice_access

from app.modules.practice.catalog import PRACTICE_CATEGORIES

from app.modules.practice.data import PRACTICE_FRAMEWORK, QUESTIONS



router = APIRouter(prefix="/practice", tags=["题库练习"])





@router.get("/access")

def practice_access(

    user_id: int | None = Depends(get_optional_user_id),

    db: Session = Depends(get_db),

):

    """是否已解锁全部刷题（购买任意一门课程）。"""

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

    """返回 MVP 365 题框架：各分类/模块目标题量与当前题量。"""

    return ok(PRACTICE_FRAMEWORK)





@router.get("/questions")

def list_questions(

    category: str | None = None,

    module: str | None = None,

    limit: int | None = Query(None, ge=1, le=100, description="不传则返回该分类/模块下全部题目"),

    user_id: int | None = Depends(get_optional_user_id),

    db: Session = Depends(get_db),

):

    require_practice_access(db, user_id)

    items = QUESTIONS

    if category:

        items = [q for q in items if q["category"] == category]

    if module:

        items = [q for q in items if q["module"] == module]

    brief = [

        {

            "id": q["id"],

            "category": q["category"],

            "module": q["module"],

            "stem": q["stem"],

            "optionCount": len(q["options"]),

        }

        for q in (items if limit is None else items[:limit])

    ]

    return ok({"total": len(items), "items": brief})





@router.get("/questions/{question_id}")

def get_question(

    question_id: int,

    user_id: int = Depends(get_current_user_id),

    db: Session = Depends(get_db),

):

    require_practice_access(db, user_id)

    q = next((x for x in QUESTIONS if x["id"] == question_id), None)

    if not q:

        from app.common.response import BusinessError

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

    results = []

    correct = 0

    for q in QUESTIONS:

        qid = str(q["id"])

        if qid not in answers:

            continue

        chosen = int(answers[qid])

        is_correct = chosen == q["answer"]

        if is_correct:

            correct += 1

        results.append({

            "questionId": q["id"],

            "correct": is_correct,

            "answer": q["answer"],

            "explanation": q["explanation"],

        })

    total = len(results)

    return ok({

        "total": total,

        "correct": correct,

        "accuracy": round(correct / total * 100, 1) if total else 0,

        "results": results,

    })


