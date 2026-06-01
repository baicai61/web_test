from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from app.common.response import BusinessError, ok
from app.config import settings
from app.database import init_db
from app.modules.admin.router import router as admin_router
from app.modules.content.router import router as content_router
from app.modules.course.router import router as course_router
from app.modules.media.router import router as media_router
from app.modules.order.router import router as order_router
from app.modules.trade.router import router as trade_router
from app.modules.user.router import router as user_router
from app.modules.learning.router import router as learning_router
from app.modules.practice.router import router as practice_router

API_ENDPOINTS = [
    {"method": "POST", "path": "/api/v1/auth/login", "desc": "用户登录"},
    {"method": "GET", "path": "/api/v1/courses", "desc": "课程列表"},
    {"method": "GET", "path": "/api/v1/courses/{id}", "desc": "课程详情"},
    {"method": "GET", "path": "/api/v1/courses/{id}/play-url", "desc": "试看/播放地址"},
    {"method": "POST", "path": "/api/v1/cart/items", "desc": "加入购物车"},
    {"method": "POST", "path": "/api/v1/orders", "desc": "创建订单"},
    {"method": "POST", "path": "/api/v1/orders/mock-pay", "desc": "Mock 支付"},
    {"method": "GET", "path": "/api/v1/content/home", "desc": "首页 Banner/推荐"},
    {"method": "GET", "path": "/api/v1/practice/questions", "desc": "题库练习"},
    {"method": "POST", "path": "/api/v1/learning/progress", "desc": "学习进度上报"},
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    description="考公在线教育平台 RESTful API — 学员端 /api/v1，管理端 /admin/v1",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(BusinessError)
async def business_error_handler(request: Request, exc: BusinessError):
    return JSONResponse(status_code=200, content={"code": exc.code, "message": exc.message, "data": None})


@app.get("/", include_in_schema=False)
def root():
    return ok({
        "name": settings.app_name,
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health",
        "studentApi": settings.api_prefix,
        "adminApi": settings.admin_prefix,
        "endpoints": API_ENDPOINTS,
        "demoAccount": {"username": "demo", "password": "123456"},
    })


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(status_code=204)


@app.get("/health")
def health():
    return {"status": "ok", "service": "edu-platform-api"}


@app.get("/guide", include_in_schema=False, response_class=HTMLResponse)
def guide():
    return """<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <title>考公在线教育平台 API</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 720px; margin: 40px auto; padding: 0 20px; color: #333; }
    h1 { color: #409eff; }
    a { color: #409eff; }
    code { background: #f5f5f5; padding: 2px 6px; border-radius: 4px; }
    li { margin: 8px 0; }
  </style>
</head>
<body>
  <h1>考公在线教育平台 API</h1>
  <p>服务已启动。业务接口前缀为 <code>/api/v1</code>，根路径 <code>/</code> 不会直接展示页面。</p>
  <ul>
    <li><a href="/docs">Swagger 接口文档</a></li>
    <li><a href="/redoc">ReDoc 接口文档</a></li>
    <li><a href="/health">健康检查</a></li>
    <li><a href="/api/v1/courses">课程列表示例</a></li>
    <li><a href="/api/v1/content/home">首页数据</a></li>
  </ul>
  <p>学员前台请访问 <code>http://localhost:5173</code>（需单独启动 frontend/student-web）。</p>
  <p>测试账号：<code>demo</code> / <code>123456</code></p>
</body>
</html>"""


api = settings.api_prefix
admin = settings.admin_prefix
app.include_router(user_router, prefix=api)
app.include_router(course_router, prefix=api)
app.include_router(media_router, prefix=api)
app.include_router(trade_router, prefix=api)
app.include_router(order_router, prefix=api)
app.include_router(content_router, prefix=api)
app.include_router(admin_router, prefix=admin)
app.include_router(learning_router, prefix=api)
app.include_router(practice_router, prefix=api)

if settings.videos_dir.exists():
    app.mount("/media/videos", StaticFiles(directory=str(settings.videos_dir)), name="videos")
