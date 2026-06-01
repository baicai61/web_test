from fastapi import APIRouter, Query

from app.common.response import ok
from app.modules.practice.data import PRACTICE_CATEGORIES, QUESTIONS

router = APIRouter(prefix="/practice", tags=["题库练习"])


@router.get("/categories")
def list_categories():
    return ok({"items": PRACTICE_CATEGORIES})


@router.get("/questions")
def list_questions(
    category: str | None = None,
    module: str | None = None,
    limit: int = Query(10, ge=1, le=50),
):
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
        for q in items[:limit]
    ]
    return ok({"total": len(items), "items": brief})


@router.get("/questions/{question_id}")
def get_question(question_id: int):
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
def submit_answers(body: dict):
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
