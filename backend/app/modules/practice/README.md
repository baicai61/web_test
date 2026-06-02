# 软件测试刷题 MVP（365 题框架）

## 结构

```
practice/
├── catalog.py          # 5 个一级分类、15 个二级模块、配额表
├── assembler.py        # 装配 + 365 题完整性校验
├── data.py             # 导出 QUESTIONS / PRACTICE_FRAMEWORK
├── router.py           # API
└── banks/              # 按领域拆分的题库源文件
    ├── foundation.py   # 70 题
    ├── design.py       # 65 题
    ├── tech.py         # 120 题
    ├── env.py          # 55 题
    └── interview.py    # 55 题
```

## 题量配额（合计 365）

| 一级分类 | 二级模块 | 题量 |
|----------|----------|------|
| 测试基础 | 测试概念与分类 | 25 |
| | 测试流程与文档 | 20 |
| | Bug管理与质量 | 25 |
| 用例与思维 | 黑盒设计方法 | 30 |
| | 场景实战题 | 35 |
| 技术专项 | 接口测试 | 35 |
| | UI自动化 | 40 |
| | 性能测试 | 25 |
| | 专项测试 | 20 |
| 环境与工具 | Linux运维 | 15 |
| | 数据库SQL | 20 |
| | 网络与抓包 | 20 |
| 面试实战 | 项目经验 | 15 |
| | 排障与场景 | 25 |
| | 软技能与趋势 | 15 |

## 解锁规则

- 用户登录且 `user_course_access` 中存在任意一条记录 → 解锁全部 365 题
- 演示账号 `demo` 在 `init_db` 时会自动开通一门课（便于本地体验）

## API

- `GET /api/v1/practice/access` — 是否已解锁（可选登录）
- `GET /api/v1/practice/categories` — 分类与模块列表
- `GET /api/v1/practice/framework` — 框架统计（各模块 target/count）
- `GET /api/v1/practice/questions?category=&module=&limit=` — 题目列表
- `GET /api/v1/practice/questions/{id}` — 题目详情（不含答案）
- `POST /api/v1/practice/submit` — 交卷评分

## 扩展至 V1（615 题）

在 `catalog.py` 的 `MODULE_QUOTAS` 中调高目标值，并在对应 `banks/*.py` 中追加题目后重启服务即可；`assembler` 会在启动时校验题量是否匹配。
