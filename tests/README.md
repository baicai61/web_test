# 考公学堂 — 自动化测试说明

## 测试分层

```
tests/
├── api/                 # 后端 API（FastAPI TestClient，无需启动服务）
│   test_auth.py         # 登录 / 注册 / me
│   test_course.py       # 课程列表 / 详情 / 筛选
│   test_media.py        # 播放地址 / 本地视频
│   test_learning.py     # 学习进度
│   test_practice.py     # 题库刷题
│   test_trade.py        # 购物车 / 收藏 / 计价
│   test_purchase_flow.py # P0 购课冒烟
├── e2e/                 # 浏览器 E2E（Playwright）
│   test_smoke_ui.py     # 页面可访问、导航
│   test_user_journey.py # 登录、刷题、加购
├── helpers/             # 断言与工具
├── conftest.py          # 全局 fixture
└── requirements*.txt
```

| 层级 | 工具 | 运行前提 | 标记 |
|------|------|----------|------|
| API | pytest + TestClient | 仅需 Python 依赖 | `@pytest.mark.api` |
| E2E | pytest-playwright | 前端 :5173 + 后端 :8000 已启动 | `@pytest.mark.e2e` |
| 冒烟 | 上述子集 | API 任意；E2E 需服务 | `@pytest.mark.smoke` |

## 快速开始

### 1. 安装 API 测试依赖

```powershell
cd d:\webtest
pip install -r tests\requirements.txt
```

### 2. 运行全部 API 测试（推荐 CI / 日常）

```powershell
cd d:\webtest\backend
python -m pytest ..\tests\api -m api -q
```

或从项目根目录：

```powershell
cd d:\webtest
python -m pytest tests/api -m api
```

### 3. 仅跑冒烟用例

```powershell
python -m pytest tests -m smoke
```

### 4. E2E 测试（需先启动前后端）

终端 1：`.\start-backend.ps1` 或 `start-backend.cmd`  
终端 2：`.\start-frontend.ps1` 或 `start-frontend.cmd`

**一键安装 E2E 依赖 + Chromium 浏览器**（推荐，避免命令粘在一起）：

```cmd
scripts\install-e2e.cmd
```

或手动分两步执行（注意是**两条独立命令**）：

```powershell
pip install -r tests\requirements-e2e.txt
python -m playwright install chromium
```

> 若提示 `Executable doesn't exist`，说明浏览器未下载成功，请重新执行 `python -m playwright install chromium`。

运行 E2E：

```powershell
python -m pytest tests/e2e -m e2e
```

### 5. PowerShell 脚本被禁止时

若出现「禁止运行脚本」，请用 **cmd 脚本**（无需改执行策略）：

```cmd
scripts\run-tests.cmd
scripts\run-tests.cmd smoke
scripts\run-tests.cmd e2e
```

自定义地址：

```powershell
$env:E2E_BASE_URL = "http://localhost:5173"
$env:E2E_API_URL = "http://localhost:8000"
python -m pytest tests/e2e -m e2e
```

## 覆盖的业务场景

- **账号**：登录成功/失败、注册、重复用户名、`/auth/me`
- **课程**：列表、关键词、分类筛选、详情章节、404
- **视频**：试看 URL、按 `video_id` 播放、本地 `data/videos` 静态文件、未购全集 403
- **学习**：进度上报、课程进度百分比、学习概览
- **题库**：科目、题目列表、详情、交卷得分
- **交易**：购物车增删、收藏、计价
- **购课 P0**：下单 → Mock 支付 → 我的课程 → 已购全集播放
- **E2E**：首页/课程/刷题/登录注册页、登录后我的学习、刷题开始、课程加购

## 与页面对应关系

| 页面路由 | 主要 API / E2E |
|----------|----------------|
| `/` | `content/home`、`test_smoke_ui` |
| `/login` `/register` | `auth/*`、`test_auth` |
| `/courses` | `courses?category=` |
| `/courses/:id` | `play-url`、`learning/progress` |
| `/practice` | `practice/*` |
| `/cart` | `cart/*` |
| `/my-courses` | `orders/my-courses` |
| `/profile` | `learning/summary`、`auth/me` |

## 注意事项

- API 测试使用内存 SQLite（`backend/edu_platform.db`），`demo` 种子数据需存在；购课用例会重复购买课程 1，属预期。
- `test_register_and_me` 每次生成随机用户名，可并行。
- E2E 在服务未启动时会 **skip** 整批，而非失败。
- 视频文件 `data/videos/1/ch1/*.mp4` 存在时，`test_local_video_served_when_file_exists` 会校验静态资源 200。
