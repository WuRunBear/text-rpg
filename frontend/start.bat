@echo off
chcp 65001 >nul
title 灵境对谈 - Vue3 Dev Server
echo ========================================
echo   灵境对谈 - 启动开发服务器
echo ========================================
echo.
cd /d "%~dp0"
echo 正在启动...
echo.
call npm run dev
pause
