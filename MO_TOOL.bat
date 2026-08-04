@echo off
chcp 65001 >nul
title GLOCAL Haravan Theme Tool

echo.
echo  ╔═══════════════════════════════════════════╗
echo  ║   GLOCAL — Haravan Theme Tool v2.0        ║
echo  ║   Đang khởi động...                       ║
echo  ╚═══════════════════════════════════════════╝
echo.

:: Kiểm tra Python
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo  [LỖI] Chưa cài Python!
    echo  Vui lòng tải tại: https://www.python.org/downloads/
    echo  Tick chọn "Add Python to PATH" khi cài.
    pause
    start https://www.python.org/downloads/
    exit /b
)

echo  [OK] Đã tìm thấy Python.

:: Tự động cài playwright nếu chưa có
python -c "import playwright" >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo  [SETUP] Đang cài thư viện playwright (chỉ lần đầu tiên)...
    python -m pip install playwright -q
    python -m playwright install chromium
    echo  [OK] Cài xong!
)

echo  [KHỞI ĐỘNG] Đang mở giao diện Tool...
echo.
python "%~dp0glocal_haravan_tool.py"

pause
