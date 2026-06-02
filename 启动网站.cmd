@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo.
echo   正在启动后端 + 前端（各开一个窗口，请勿关闭）...
echo   网站地址: http://localhost:5173
echo   刷题地址: http://localhost:5173/practice
echo.

start "考公学堂-后端" cmd /k "%~dp0start-backend.cmd"
timeout /t 3 /nobreak >nul
start "考公学堂-前端" cmd /k "%~dp0start-frontend.cmd"

echo   已弹出两个窗口，稍等几秒后在浏览器打开:
echo   http://localhost:5173
echo.
pause
