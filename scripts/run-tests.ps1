# 考公学堂自动化测试入口
# 若提示「禁止运行脚本」，请用 cmd 版: scripts\run-tests.cmd
# 或: powershell -ExecutionPolicy Bypass -File .\scripts\run-tests.ps1
#
# 用法:
#   .\scripts\run-tests.ps1           # 仅 API
#   .\scripts\run-tests.ps1 -E2E      # API + E2E（需前后端已启动）
#   .\scripts\run-tests.ps1 -Smoke    # 冒烟子集

param(
    [switch]$E2E,
    [switch]$Smoke
)

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

$pytestArgs = @("tests")
if ($Smoke) {
    $pytestArgs += @("-m", "smoke")
} elseif (-not $E2E) {
    $pytestArgs = @("tests/api", "-m", "api")
} else {
    $pytestArgs = @("tests", "-m", "api or e2e")
}

Write-Host ">> pytest $($pytestArgs -join ' ')" -ForegroundColor Cyan
python -m pytest @pytestArgs
exit $LASTEXITCODE
