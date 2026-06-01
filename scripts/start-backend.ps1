$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot\..\backend

Write-Host ""
Write-Host "  后端 API 启动中..." -ForegroundColor Cyan
Write-Host "  引导页:  http://127.0.0.1:8000/guide" -ForegroundColor Green
Write-Host "  Swagger: http://127.0.0.1:8000/docs" -ForegroundColor Green
Write-Host ""

# 检查 8000 端口是否已被占用
$portInUse = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
if ($portInUse) {
    Write-Host "  [提示] 端口 8000 已在监听，后端可能已在运行。" -ForegroundColor Yellow
    Write-Host "  请在浏览器打开: http://127.0.0.1:8000/guide" -ForegroundColor Yellow
    Write-Host "  若要重启，请先关闭占用 8000 端口的终端窗口。" -ForegroundColor Yellow
    Write-Host ""
    pause
    exit 0
}

python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "  [错误] 启动失败。请安装依赖:" -ForegroundColor Red
    Write-Host "  cd backend" -ForegroundColor Gray
    Write-Host "  pip install -r requirements.txt" -ForegroundColor Gray
    Write-Host ""
    pause
    exit 1
}
