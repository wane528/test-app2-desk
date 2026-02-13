# 停止开发环境服务
Write-Host "正在停止开发环境服务..." -ForegroundColor Yellow

# 查找并停止 uvicorn 进程
$uvicornProcesses = Get-Process | Where-Object { $_.Path -like "*python*" -and $_.CommandLine -like "*uvicorn*" }
foreach ($process in $uvicornProcesses) {
    Stop-Process -Id $process.Id -Force
    Write-Host "  ✓ 已停止后端服务 (PID: $($process.Id))" -ForegroundColor Green
}

# 查找并停止 Node 进程
$nodeProcesses = Get-Process | Where-Object { $_.Path -like "*node*" -and $_.CommandLine -like "*vite*" }
foreach ($process in $nodeProcesses) {
    Stop-Process -Id $process.Id -Force
    Write-Host "  ✓ 已停止前端服务 (PID: $($process.Id))" -ForegroundColor Green
}

Write-Host ""
Write-Host "服务已全部停止" -ForegroundColor Green