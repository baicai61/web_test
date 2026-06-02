"""非 LLM 推题规则引擎：错题优先 → 薄弱模块 → 未做题。"""

from __future__ import annotations

import random
from sqlalchemy.orm import Session

from app.modules.practice.data import QUESTIONS
from app.modules.practice.models import UserWrongQuestion
from app.modules.practice.service import QUESTION_MAP, get_answered_question_ids, get_module_accuracy


def recommend_questions(
    db: Session,
    user_id: int,
    count: int = 10,
    strategy: str = "smart",
) -> dict:
    if strategy == "wrong_first":
        ids = _wrong_first(db, user_id, count)
        reason = "优先复习错题本中的题目"
    elif strategy == "weak_module":
        ids = _weak_module(db, user_id, count)
        reason = "针对正确率偏低的模块推题"
    elif strategy == "unseen":
        ids = _unseen(db, user_id, count)
        reason = "推送尚未练习的新题"
    else:
        ids, reason = _smart(db, user_id, count)

    items = []
    for qid in ids:
        q = QUESTION_MAP.get(qid)
        if not q:
            continue
        items.append(
            {
                "id": qid,
                "category": q["category"],
                "module": q["module"],
                "stem": q["stem"],
                "optionCount": len(q["options"]),
            }
        )
    return {"strategy": strategy, "reason": reason, "total": len(items), "items": items}


def _wrong_first(db: Session, user_id: int, count: int) -> list[int]:
    rows = (
        db.query(UserWrongQuestion)
        .filter(UserWrongQuestion.user_id == user_id, UserWrongQuestion.mastered.is_(False))
        .order_by(UserWrongQuestion.wrong_count.desc(), UserWrongQuestion.last_wrong_at.desc())
        .limit(count)
        .all()
    )
    return [r.question_id for r in rows]


def _weak_module(db: Session, user_id: int, count: int) -> list[int]:
    mod_stats = get_module_accuracy(db, user_id)
    weak_mods = sorted(mod_stats.keys(), key=lambda m: mod_stats[m]["accuracy"])
    if not weak_mods:
        weak_mods = list({q["module"] for q in QUESTIONS})

    picked: list[int] = []
    for mod in weak_mods:
        pool = [q["id"] for q in QUESTIONS if q["module"] == mod]
        random.shuffle(pool)
        for qid in pool:
            if qid not in picked:
                picked.append(qid)
            if len(picked) >= count:
                return picked
    return picked[:count]


def _unseen(db: Session, user_id: int, count: int) -> list[int]:
    answered = get_answered_question_ids(db, user_id)
    pool = [q["id"] for q in QUESTIONS if q["id"] not in answered]
    random.shuffle(pool)
    return pool[:count]


def _smart(db: Session, user_id: int, count: int) -> tuple[list[int], str]:
    picked: list[int] = []
    wrong_ids = _wrong_first(db, user_id, min(count, max(3, count // 2)))
    picked.extend(wrong_ids)
    remaining = count - len(picked)
    if remaining > 0:
        mod_stats = get_module_accuracy(db, user_id)
        weak_mods = sorted(mod_stats.keys(), key=lambda m: mod_stats[m]["accuracy"]) if mod_stats else []
        for mod in weak_mods:
            if remaining <= 0:
                break
            pool = [
                q["id"]
                for q in QUESTIONS
                if q["module"] == mod and q["id"] not in picked
            ]
            random.shuffle(pool)
            for qid in pool[:remaining]:
                picked.append(qid)
                remaining -= 1
                if remaining <= 0:
                    break
    if len(picked) < count:
        answered = get_answered_question_ids(db, user_id)
        pool = [q["id"] for q in QUESTIONS if q["id"] not in picked and q["id"] not in answered]
        random.shuffle(pool)
        picked.extend(pool[: count - len(picked)])

    if wrong_ids:
        reason = f"含 {len(wrong_ids)} 道错题复习 + 薄弱模块/新题补充"
    elif mod_stats := get_module_accuracy(db, user_id):
        weakest = min(mod_stats.values(), key=lambda s: s["accuracy"])
        reason = f"薄弱模块「{min(mod_stats, key=lambda m: mod_stats[m]['accuracy'])}」强化（正确率 {weakest['accuracy']}%）"
    else:
        reason = "新用户入门：随机覆盖各模块基础题"
    return picked[:count], reason
