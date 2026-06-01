# 考公在线教育平台 (edu-platform)

前后端分离的在线教育平台 MVP，覆盖：课程浏览、视频试看、购物车/收藏、下单支付（Mock）、我的课程。

## 技术栈

| 层级 | 方案 |
|------|------|
| 学员前台 | Vue 3 + Vite + Pinia + Element Plus |
| 管理后台 | Vue 3 + Vite（二期） |
| 后端 API | FastAPI + SQLAlchemy |
| 数据 | MySQL 8 + Redis |
| 文档 | OpenAPI 3（按模块拆分） |
| 测试 | pytest + requests / Selenium |

## 目录结构

```
edu-platform/
├── docs/openapi/          # 接口文档
├── backend/               # FastAPI 业务服务
├── frontend/student-web/  # 学员前台
├── mock/                  # 本地 Mock Server
└── tests/                 # API / E2E 测试
```

## 快速启动

### 1. 基础设施

```bash
docker compose up -d
```

### 2. 后端 API

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

访问 Swagger：http://localhost:8000/docs

访问根路径会返回 API 索引 JSON；浏览器引导页：http://localhost:8000/guide

Windows 快捷启动：

```powershell
.\scripts\start-backend.ps1   # 后端 API
.\scripts\start-frontend.ps1  # 学员前台
.\scripts\start-mock.ps1      # Mock Server
```

### 3. Mock Server（前端独立开发）

```bash
cd mock
pip install -r requirements.txt
python mock_server.py
```

Mock 地址：http://localhost:3001

### 4. 学员前台

```bash
cd frontend/student-web
npm install
npm run dev
```

### 5. 接口测试

```bash
pip install -r tests/requirements.txt
pytest tests/api -v
```

## API 约定

- 学员端：`/api/v1/...`
- 管理端：`/admin/v1/...`
- 认证：`Authorization: Bearer <token>`
- 统一响应：`{ "code": 0, "message": "ok", "data": {} }`

## MVP 核心链路

登录 → 浏览课程 → 试看 → 加购 → 结算 → 创建订单 → Mock 支付 → 我的课程

## 分期计划

| 阶段 | 交付 |
|------|------|
| MVP | 登录、课程、试看、下单(Mock)、我的课程 |
| V1 | 购物车、收藏、真实支付、管理后台 |
| V2 | 优惠券、会员、数据统计 |
