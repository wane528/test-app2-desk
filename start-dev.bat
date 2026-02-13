@echo off
chcp 65001 >nul
title 财务年报分析系统 - 开发环境启动

echo.
echo ========================================
echo   财务咨询师年报对比分析系统
echo         本地开发环境启动
echo ========================================
echo.

REM 检查 PowerShell 脚本执行策略
powershell -Command "Get-ExecutionPolicy" | findstr "Restricted" >nul
if %errorlevel% equ 0 (
    echo [警告] PowerShell 脚本执行策略受限，正在启用临时执行策略...
    powershell -ExecutionPolicy Bypass -File "%~dp0start-dev.ps1"
) else (
    powershell -ExecutionPolicy Bypass -File "%~dp0start-dev.ps1"
)

pause