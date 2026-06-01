@echo off
chcp 65001 >nul
title 考公学堂 - Mock Server
cd /d "%~dp0mock"

echo.
echo   Mock Server: http://localhost:3001
echo.

python mock_server.py
pause
