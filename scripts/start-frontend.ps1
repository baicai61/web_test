# 确保 Node.js 在 PATH 中
$nodeDir = "C:\Program Files\nodejs"
if (Test-Path "$nodeDir\npm.cmd") {
    if ($env:Path -notlike "*$nodeDir*") {
        $env:Path = "$nodeDir;" + $env:Path
    }
} else {
    Write-Host ""
    Write-Host "  [错误] 未找到 Node.js / npm" -ForegroundColor Red
    Write-Host "  请先安装: winget install OpenJS.NodeJS.LTS" -ForegroundColor Yellow
    Write-Host "  安装后关闭并重新打开 PowerShell" -ForegroundColor Yellow
    Write-Host ""
    exit 1
}

Set-Location $PSScriptRoot\..\frontend\student-web

if (-not (Test-Path node_modules)) {
    Write-Host "Installing dependencies..."
    npm install
}

Write-Host ""
Write-Host "学员前台: http://localhost:5173" -ForegroundColor Green
Write-Host "请确保后端已启动: http://127.0.0.1:8000" -ForegroundColor Yellow
Write-Host ""

npm run dev
