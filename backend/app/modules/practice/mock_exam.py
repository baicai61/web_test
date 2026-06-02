"""模考模板与抽题规则。"""

from __future__ import annotations

import random

from app.modules.practice.catalog import PRACTICE_CATEGORIES
from app.modules.practice.data import QUESTIONS

MOCK_EXAM_TEMPLATES = [
    {
        "id": "quick-15",
        "title": "极速模考 · 15 题",
        "description": "跨模块综合抽样，检验整体掌握度",
        "durationMinutes": 15,
        "questionCount": 15,
        "category": None,
    },
    {
        "id": "foundation-25",
        "title": "测试基础专项模考",
        "description": "覆盖测试概念、流程、Bug 管理三大模块",
        "durationMinutes": 30,
        "questionCount": 25,
        "category": "foundation",
    },
    {
        "id": "tech-30",
        "title": "技术专项模考",
        "description": "接口 / UI 自动化 / 性能 / 专项测试综合",
        "durationMinutes": 40,
        "questionCount": 30,
        "category": "tech",
    },
    {
        "id": "full-50",
        "title": "全真综合模考 · 50 题",
        "description": "五大分类均衡抽题，模拟真实考试强度",
        "durationMinutes": 60,
        "questionCount": 50,
        "category": None,
    },
]

TEMPLATE_MAP = {t["id"]: t for t in MOCK_EXAM_TEMPLATES}


def list_templates() -> list[dict]:
    return [
        {
            "id": t["id"],
            "title": t["title"],
            "description": t["description"],
            "durationMinutes": t["durationMinutes"],
            "questionCount": t["questionCount"],
            "category": t.get("category"),
        }
        for t in MOCK_EXAM_TEMPLATES
    ]


def pick_questions(template_id: str) -> tuple[dict, list[int]]:
    tpl = TEMPLATE_MAP.get(template_id)
    if not tpl:
        raise ValueError("MOCK_EXAM_NOT_FOUND")

    count = tpl["questionCount"]
    category = tpl.get("category")

    if category:
        pool = [q["id"] for q in QUESTIONS if q["category"] == category]
    else:
        pool = _balanced_pick(count)

    random.shuffle(pool)
    if category:
        ids = pool[:count]
    else:
        ids = pool

    return tpl, ids


def _balanced_pick(total: int) -> list[int]:
    """按分类均衡抽题。"""
    per_cat = max(1, total // len(PRACTICE_CATEGORIES))
    picked: list[int] = []
    for cat in PRACTICE_CATEGORIES:
        cat_pool = [q["id"] for q in QUESTIONS if q["category"] == cat["id"]]
        random.shuffle(cat_pool)
        picked.extend(cat_pool[:per_cat])
    random.shuffle(picked)
    if len(picked) < total:
        rest = [q["id"] for q in QUESTIONS if q["id"] not in picked]
        random.shuffle(rest)
        picked.extend(rest[: total - len(picked)])
    return picked[:total]
