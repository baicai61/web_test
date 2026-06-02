"""刷题记录、错题本、会话持久化。"""

from __future__ import annotations

import json
from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.modules.practice.data import QUESTIONS
from app.modules.practice.models import PracticeSession, UserQuestionRecord, UserWrongQuestion

QUESTION_MAP = {q["id"]: q for q in QUESTIONS}


def parse_question_ids(raw: str) -> list[int]:
    if not raw:
        return []
    return [int(x) for x in json.loads(raw)]


def dump_question_ids(ids: list[int]) -> str:
    return json.dumps(ids)


def record_answers(
    db: Session,
    user_id: int,
    answers: dict[str, int],
    *,
    session_id: int | None = None,
) -> tuple[list[dict], int, int]:
    """写入答题记录并维护错题本，返回 (results, correct, total)。"""
    results: list[dict] = []
    correct = 0
    total = 0

    for qid_str, chosen in answers.items():
        qid = int(qid_str)
        q = QUESTION_MAP.get(qid)
        if not q:
            continue
        chosen_idx = int(chosen)
        is_correct = chosen_idx == q["answer"]
        total += 1
        if is_correct:
            correct += 1
        else:
            _upsert_wrong(db, user_id, qid, chosen_idx)

        db.add(
            UserQuestionRecord(
                user_id=user_id,
                question_id=qid,
                session_id=session_id,
                chosen_answer=chosen_idx,
                is_correct=is_correct,
            )
        )
        results.append(
            {
                "questionId": qid,
                "correct": is_correct,
                "answer": q["answer"],
                "explanation": q["explanation"],
            }
        )

    db.commit()
    return results, correct, total


def finish_session(
    db: Session,
    session: PracticeSession,
    correct: int,
    total: int,
    duration_seconds: int | None = None,
) -> None:
    session.correct_count = correct
    session.total_questions = total
    session.accuracy = round(correct / total * 100, 1) if total else 0.0
    session.status = "finished"
    session.finished_at = datetime.utcnow()
    if duration_seconds is not None:
        session.duration_seconds = duration_seconds
    db.commit()


def _upsert_wrong(db: Session, user_id: int, question_id: int, chosen: int) -> None:
    row = (
        db.query(UserWrongQuestion)
        .filter(
            UserWrongQuestion.user_id == user_id,
            UserWrongQuestion.question_id == question_id,
        )
        .first()
    )
    if row:
        row.wrong_count += 1
        row.last_chosen_answer = chosen
        row.last_wrong_at = datetime.utcnow()
        row.mastered = False
    else:
        db.add(
            UserWrongQuestion(
                user_id=user_id,
                question_id=question_id,
                wrong_count=1,
                last_chosen_answer=chosen,
            )
        )


def get_wrong_book_items(db: Session, user_id: int) -> list[dict]:
    rows = (
        db.query(UserWrongQuestion)
        .filter(UserWrongQuestion.user_id == user_id, UserWrongQuestion.mastered.is_(False))
        .order_by(UserWrongQuestion.last_wrong_at.desc())
        .all()
    )
    items = []
    for row in rows:
        q = QUESTION_MAP.get(row.question_id)
        if not q:
            continue
        items.append(
            {
                "questionId": row.question_id,
                "category": q["category"],
                "module": q["module"],
                "stem": q["stem"][:80] + ("…" if len(q["stem"]) > 80 else ""),
                "wrongCount": row.wrong_count,
                "lastWrongAt": row.last_wrong_at.isoformat() + "Z",
            }
        )
    return items


def mark_wrong_mastered(db: Session, user_id: int, question_id: int) -> bool:
    row = (
        db.query(UserWrongQuestion)
        .filter(
            UserWrongQuestion.user_id == user_id,
            UserWrongQuestion.question_id == question_id,
        )
        .first()
    )
    if not row:
        return False
    row.mastered = True
    db.commit()
    return True


def get_answered_question_ids(db: Session, user_id: int) -> set[int]:
    rows = db.query(UserQuestionRecord.question_id).filter(UserQuestionRecord.user_id == user_id).distinct().all()
    return {r[0] for r in rows}


def get_module_accuracy(db: Session, user_id: int) -> dict[str, dict]:
    """按模块统计答题数与正确率。"""
    stats: dict[str, dict] = {}
    records = db.query(UserQuestionRecord).filter(UserQuestionRecord.user_id == user_id).all()
    for rec in records:
        q = QUESTION_MAP.get(rec.question_id)
        if not q:
            continue
        mod = q["module"]
        if mod not in stats:
            stats[mod] = {"answered": 0, "correct": 0, "category": q["category"]}
        stats[mod]["answered"] += 1
        if rec.is_correct:
            stats[mod]["correct"] += 1
    for mod, s in stats.items():
        s["accuracy"] = round(s["correct"] / s["answered"] * 100, 1) if s["answered"] else 0
    return stats


def get_practice_stats(db: Session, user_id: int) -> dict:
    total_answered = db.query(UserQuestionRecord).filter(UserQuestionRecord.user_id == user_id).count()
    total_correct = (
        db.query(UserQuestionRecord)
        .filter(UserQuestionRecord.user_id == user_id, UserQuestionRecord.is_correct.is_(True))
        .count()
    )
    wrong_count = (
        db.query(UserWrongQuestion)
        .filter(UserWrongQuestion.user_id == user_id, UserWrongQuestion.mastered.is_(False))
        .count()
    )
    sessions_count = (
        db.query(PracticeSession)
        .filter(PracticeSession.user_id == user_id, PracticeSession.status == "finished")
        .count()
    )
    accuracy = round(total_correct / total_answered * 100, 1) if total_answered else 0.0

    module_stats = []
    for mod, s in get_module_accuracy(db, user_id).items():
        module_stats.append(
            {
                "module": mod,
                "category": s["category"],
                "answered": s["answered"],
                "accuracy": s["accuracy"],
            }
        )
    module_stats.sort(key=lambda x: x["accuracy"])

    recent = (
        db.query(PracticeSession)
        .filter(PracticeSession.user_id == user_id, PracticeSession.status == "finished")
        .order_by(PracticeSession.finished_at.desc())
        .limit(5)
        .all()
    )
    recent_sessions = [
        {
            "sessionId": s.id,
            "title": s.title,
            "mode": s.mode,
            "accuracy": s.accuracy,
            "totalQuestions": s.total_questions,
            "finishedAt": s.finished_at.isoformat() + "Z" if s.finished_at else None,
        }
        for s in recent
    ]

    return {
        "totalAnswered": total_answered,
        "totalCorrect": total_correct,
        "accuracy": accuracy,
        "wrongCount": wrong_count,
        "sessionsCount": sessions_count,
        "moduleStats": module_stats,
        "recentSessions": recent_sessions,
    }


def get_daily_answered_count(db: Session, user_id: int) -> int:
    today = datetime.utcnow().date()
    return (
        db.query(func.count(UserQuestionRecord.id))
        .filter(
            UserQuestionRecord.user_id == user_id,
            func.date(UserQuestionRecord.created_at) == today,
        )
        .scalar()
        or 0
    )
