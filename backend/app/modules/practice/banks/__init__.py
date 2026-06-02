"""按模块拆分的软件测试题库（MVP 365 题）。"""

from app.modules.practice.banks.design import DESIGN_QUESTIONS
from app.modules.practice.banks.env import ENV_QUESTIONS
from app.modules.practice.banks.foundation import FOUNDATION_QUESTIONS
from app.modules.practice.banks.interview import INTERVIEW_QUESTIONS
from app.modules.practice.banks.tech import TECH_QUESTIONS

_CATEGORY_FOR_MODULE: dict[str, str] = {
    "测试概念与分类": "foundation",
    "测试流程与文档": "foundation",
    "Bug管理与质量": "foundation",
    "黑盒设计方法": "design",
    "场景实战题": "design",
    "接口测试": "tech",
    "UI自动化": "tech",
    "性能测试": "tech",
    "专项测试": "tech",
    "Linux运维": "env",
    "数据库SQL": "env",
    "网络与抓包": "env",
    "项目经验": "interview",
    "排障与场景": "interview",
    "软技能与趋势": "interview",
}

_RAW_BANKS: list[tuple[str, list[dict]]] = [
    ("foundation", FOUNDATION_QUESTIONS),
    ("design", DESIGN_QUESTIONS),
    ("tech", TECH_QUESTIONS),
    ("env", ENV_QUESTIONS),
    ("interview", INTERVIEW_QUESTIONS),
]


def assemble_questions() -> list[dict]:
    """合并各模块题库并分配全局 id。"""
    out: list[dict] = []
    next_id = 1
    for expected_cat, items in _RAW_BANKS:
        for item in items:
            module = item["module"]
            cat = _CATEGORY_FOR_MODULE.get(module)
            if cat != expected_cat:
                raise ValueError(
                    f"模块 {module!r} 应属于 {expected_cat!r}，映射为 {cat!r}",
                )
            out.append({
                "id": next_id,
                "category": cat,
                "module": module,
                "stem": item["stem"],
                "options": item["options"],
                "answer": item["answer"],
                "explanation": item["explanation"],
            })
            next_id += 1
    return out
