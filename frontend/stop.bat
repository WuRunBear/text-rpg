@echo off
chcp 65001 >nul
echo ========================================
echo   灵境对谈 - 停止开发服务器
echo ========================================
echo.
echo 正在查找运行中的进程...

:: 查找并终止监听 5173 或 3000 端口的 node 进程
for /f "tokens=5" %%p in ('netstat -aon 2^>nul ^| findstr /r ":5173.*LISTENING :3000.*LISTENING"') do (
    echo 发现进程 PID: %%p，正在停止...
    taskkill /F /PID %%p >nul 2>&1
)

echo.
echo 开发服务器已停止
timeout /t 3 >nul
