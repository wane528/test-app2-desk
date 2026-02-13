@echo off
title 停止开发环境服务
chcp 65001 >nul

echo.
echo 正在停止开发环境服务...
echo.

powershell -ExecutionPolicy Bypass -File "%~dp0stop-dev.ps1"

echo.
pause