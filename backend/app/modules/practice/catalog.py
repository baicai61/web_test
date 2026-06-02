"""软件测试刷题：一级分类、二级模块及 MVP 365 题配额。"""

PRACTICE_CATEGORIES = [
    {
        "id": "foundation",
        "name": "测试基础",
        "icon": "📚",
        "modules": ["测试概念与分类", "测试流程与文档", "Bug管理与质量"],
    },
    {
        "id": "design",
        "name": "用例与思维",
        "icon": "🧠",
        "modules": ["黑盒设计方法", "场景实战题"],
    },
    {
        "id": "tech",
        "name": "技术专项",
        "icon": "🔧",
        "modules": ["接口测试", "UI自动化", "性能测试", "专项测试"],
    },
    {
        "id": "env",
        "name": "环境与工具",
        "icon": "💻",
        "modules": ["Linux运维", "数据库SQL", "网络与抓包"],
    },
    {
        "id": "interview",
        "name": "面试实战",
        "icon": "🎤",
        "modules": ["项目经验", "排障与场景", "软技能与趋势"],
    },
]

# (category_id, module_name) -> MVP 目标题量，合计 365
MODULE_QUOTAS: dict[tuple[str, str], int] = {
    ("foundation", "测试概念与分类"): 25,
    ("foundation", "测试流程与文档"): 20,
    ("foundation", "Bug管理与质量"): 25,
    ("design", "黑盒设计方法"): 30,
    ("design", "场景实战题"): 35,
    ("tech", "接口测试"): 35,
    ("tech", "UI自动化"): 40,
    ("tech", "性能测试"): 25,
    ("tech", "专项测试"): 20,
    ("env", "Linux运维"): 15,
    ("env", "数据库SQL"): 20,
    ("env", "网络与抓包"): 20,
    ("interview", "项目经验"): 15,
    ("interview", "排障与场景"): 25,
    ("interview", "软技能与趋势"): 15,
}

MVP_TOTAL = sum(MODULE_QUOTAS.values())

CATEGORY_BY_ID = {c["id"]: c for c in PRACTICE_CATEGORIES}


def module_stats(questions: list[dict]) -> list[dict]:
    """按模块统计实际题量，供 API 与校验使用。"""
    counts: dict[tuple[str, str], int] = {k: 0 for k in MODULE_QUOTAS}
    for q in questions:
        key = (q["category"], q["module"])
        if key in counts:
            counts[key] += 1
    rows = []
    for (cat_id, module), target in MODULE_QUOTAS.items():
        cat = CATEGORY_BY_ID[cat_id]
        rows.append({
            "categoryId": cat_id,
            "categoryName": cat["name"],
            "module": module,
            "target": target,
            "count": counts[(cat_id, module)],
            "complete": counts[(cat_id, module)] >= target,
        })
    return rows
