@echo off
cd /d "%~dp0.."
echo Installing E2E dependencies...
pip install -r tests\requirements-e2e.txt
if errorlevel 1 exit /b 1
echo.
echo Installing Playwright Chromium (may take a few minutes)...
python -m playwright install chromium
exit /b %ERRORLEVEL%
