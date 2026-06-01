@echo off
chcp 65001 >nul
title 考公学堂 - 后端 API
cd /d "%~dp0backend"

echo.
echo   后端 API 启动中...
echo   引导页:  http://127.0.0.1:8000/guide
echo   Swagger: http://127.0.0.1:8000/docs
echo.

REM 检查 8000 是否已在监听
netstat -ano | findstr /R /C:":8000 .*LISTENING" >nul 2>&1
if %errorlevel%==0 (
    echo   [提示] 端口 8000 已在监听，后端可能已在运行。
    echo   浏览器打开: http://127.0.0.1:8000/guide
    echo   若要重启，请先关闭旧的后端终端窗口。
    echo.
    pause
    exit /b 0
)

python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
if errorlevel 1 (
    echo.
    echo   [错误] 启动失败，请安装依赖:
    echo   cd backend
    echo   pip install -r requirements.txt
    echo.
)
pause
