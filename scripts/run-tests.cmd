@echo off
REM 绕过 PowerShell 执行策略，运行自动化测试
REM 用法: scripts\run-tests.cmd              (仅 API)
REM       scripts\run-tests.cmd e2e         (API + Playwright E2E)
REM       scripts\run-tests.cmd selenium    (Selenium UI，需前后端已启动)
REM       scripts\run-tests.cmd smoke       (冒烟)

cd /d "%~dp0.."
set ARGS=tests\api -m api

if /i "%~1"=="e2e" set ARGS=tests -m "api or e2e"
if /i "%~1"=="selenium" set ARGS=tests\ui_selenium\tests -m selenium
if /i "%~1"=="smoke" set ARGS=tests -m smoke

echo ^>^> python -m pytest %ARGS%
python -m pytest %ARGS%
exit /b %ERRORLEVEL%
