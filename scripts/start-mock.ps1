Set-Location $PSScriptRoot\..\mock
Write-Host "Starting Mock Server at http://localhost:3001"
python mock_server.py
