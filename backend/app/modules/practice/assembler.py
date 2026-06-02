"""题库装配与 MVP 365 题完整性校验。"""

from app.modules.practice.banks import assemble_questions
from app.modules.practice.catalog import MODULE_QUOTAS, MVP_TOTAL, module_stats


def build_questions() -> list[dict]:
    questions = assemble_questions()
    _validate(questions)
    return questions


def _validate(questions: list[dict]) -> None:
    if len(questions) != MVP_TOTAL:
        raise ValueError(f"题库总量应为 {MVP_TOTAL}，当前为 {len(questions)}")

    counts: dict[tuple[str, str], int] = {k: 0 for k in MODULE_QUOTAS}
    for q in questions:
        key = (q["category"], q["module"])
        if key not in counts:
            raise ValueError(f"未知模块: {key}")
        counts[key] += 1

    for key, target in MODULE_QUOTAS.items():
        actual = counts[key]
        if actual != target:
            cat, mod = key
            raise ValueError(
                f"模块 [{cat}/{mod}] 目标 {target} 题，实际 {actual} 题",
            )

    ids = [q["id"] for q in questions]
    if ids != list(range(1, MVP_TOTAL + 1)):
        raise ValueError("题目 id 必须从 1 连续递增到 365")

    for q in questions:
        if len(q["options"]) < 2:
            raise ValueError(f"题目 {q['id']} 选项不足")
        if not (0 <= q["answer"] < len(q["options"])):
            raise ValueError(f"题目 {q['id']} 答案索引非法")


def framework_summary(questions: list[dict]) -> dict:
    stats = module_stats(questions)
    by_category: dict[str, dict] = {}
    for row in stats:
        cid = row["categoryId"]
        if cid not in by_category:
            by_category[cid] = {
                "id": cid,
                "name": row["categoryName"],
                "target": 0,
                "count": 0,
                "modules": [],
            }
        by_category[cid]["target"] += row["target"]
        by_category[cid]["count"] += row["count"]
        by_category[cid]["modules"].append({
            "name": row["module"],
            "target": row["target"],
            "count": row["count"],
        })
    return {
        "version": "mvp-365",
        "total": len(questions),
        "targetTotal": MVP_TOTAL,
        "categories": list(by_category.values()),
        "modules": stats,
    }
