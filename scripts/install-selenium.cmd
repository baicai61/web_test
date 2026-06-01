@echo off
chcp 65001 >nul
cd /d "%~dp0.."
echo.
echo   安装 Selenium E2E 依赖...
echo.
pip install -r tests\requirements-selenium.txt
if errorlevel 1 exit /b 1
echo.
echo   完成。运行测试前请先启动前后端，然后执行:
echo   python -m pytest tests\ui_selenium\tests -m selenium -v
echo.
pause
