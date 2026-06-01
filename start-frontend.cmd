@echo off
chcp 65001 >nul
title 考公学堂 - 学员前台
cd /d "%~dp0frontend\student-web"

set "NPM=C:\Program Files\nodejs\npm.cmd"
if not exist "%NPM%" (
    echo.
    echo   [错误] 未找到 Node.js，请先安装:
    echo   winget install OpenJS.NodeJS.LTS
    echo   安装后关闭并重新打开终端
    echo.
    pause
    exit /b 1
)

if not exist "node_modules" (
    echo.
    echo   首次运行，正在安装依赖...
    echo.
    call "%NPM%" install
)

echo.
echo   学员前台: http://localhost:5173
echo   请先确保后端已启动: http://127.0.0.1:8000
echo.

call "%NPM%" run dev
pause
