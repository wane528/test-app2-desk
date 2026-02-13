# 财务咨询师年报对比分析系统 - 一键启动脚本
# 使用方法: powershell -ExecutionPolicy Bypass -File start-dev.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  财务咨询师年报对比分析系统" -ForegroundColor Cyan
Write-Host "          本地开发环境启动" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查必需的工具
Write-Host "检查必需的工具..." -ForegroundColor Yellow

$requiredTools = @{
    "python" = "Python 3.11"
    "npm" = "Node.js/npm"
    "psql" = "PostgreSQL"
    "redis-cli" = "Redis"
}

$missingTools = @()

foreach ($tool in $requiredTools.Keys) {
    $command = Get-Command $tool -ErrorAction SilentlyContinue
    if ($command) {
        Write-Host "  ✓ $tool ($($requiredTools[$tool]))" -ForegroundColor Green
    } else {
        Write-Host "  ✗ $tool - 未安装" -ForegroundColor Red
        $missingTools += $tool
    }
}

if ($missingTools.Count -gt 0) {
    Write-Host ""
    Write-Host "请先安装以下工具:" -ForegroundColor Red
    Write-Host "  1. Python 3.11+: https://www.python.org/downloads/" -ForegroundColor White
    Write-Host "  2. Node.js/npm: https://nodejs.org/" -ForegroundColor White
    Write-Host "  3. PostgreSQL: https://www.postgresql.org/download/" -ForegroundColor White
    Write-Host "  4. Redis: https://redis.io/download" -ForegroundColor White
    Write-Host ""
    exit 1
}

Write-Host ""

# 创建环境配置文件
if (!(Test-Path ".env.local")) {
    Write-Host "创建 .env.local 配置文件..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env.local"
    Write-Host "  ✓ 已创建 .env.local" -ForegroundColor Green
    Write-Host "  请编辑 .env.local 文件，设置数据库连接和 DeepSeek API Key" -ForegroundColor Yellow
    Write-Host ""
}

# 检查后端依赖
Write-Host "检查后端依赖..." -ForegroundColor Yellow
if (!(Test-Path "backend\venv")) {
    Write-Host "  创建 Python 虚拟环境..." -ForegroundColor Yellow
    python -m venv backend\venv
    Write-Host "  ✓ 虚拟环境已创建" -ForegroundColor Green
}

& backend\venv\Scripts\Activate.ps1

Write-Host "  安装/更新后端依赖..." -ForegroundColor Yellow
pip install -q -r backend\requirements.txt 2>$null
Write-Host "  ✓ 后端依赖已安装" -ForegroundColor Green

# 检查前端依赖
Write-Host "检查前端依赖..." -ForegroundColor Yellow
if (!(Test-Path "frontend\node_modules")) {
    Write-Host "  安装前端依赖..." -ForegroundColor Yellow
    Set-Location frontend
    npm install 2>$null
    Set-Location ..
    Write-Host "  ✓ 前端依赖已安装" -ForegroundColor Green
}

# 创建上传目录
if (!(Test-Path "backend\uploads")) {
    Write-Host "创建上传目录..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Path "backend\uploads" -Force | Out-Null
    Write-Host "  ✓ 上传目录已创建" -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  启动服务" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 启动后端
Write-Host "启动后端服务 (端口 8000)..." -ForegroundColor Yellow
$backendProcess = Start-Process -FilePath "python" -ArgumentList @(
    "-m", "uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"
) -WorkingDirectory "backend" -PassThru

Write-Host "  ✓ 后端服务已启动: http://localhost:8000" -ForegroundColor Green

# 启动前端
Write-Host "启动前端服务 (端口 5173)..." -ForegroundColor Yellow
$frontendProcess = Start-Process -FilePath "npm" -ArgumentList @(
    "run", "dev"
) -WorkingDirectory "frontend" -PassThru

Write-Host "  ✓ 前端服务已启动: http://localhost:5173" -ForegroundColor Green

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  服务启动成功！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "访问地址:" -ForegroundColor Cyan
Write-Host "  前端: http://localhost:5173" -ForegroundColor White
Write-Host "  后端: http://localhost:8000" -ForegroundColor White
Write-Host "  API文档: http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Yellow
Write-Host ""

# 等待用户中断
try {
    $null = $host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
} finally {
    Write-Host ""
    Write-Host "正在停止服务..." -ForegroundColor Yellow

    if ($backendProcess) {
        Stop-Process -Id $backendProcess.Id -Force
        Write-Host "  ✓ 后端服务已停止" -ForegroundColor Green
    }

    if ($frontendProcess) {
        Stop-Process -Id $frontendProcess.Id -Force
        Write-Host "  ✓ 前端服务已停止" -ForegroundColor Green
    }

    Write-Host ""
    Write-Host "服务已停止" -ForegroundColor Green
}