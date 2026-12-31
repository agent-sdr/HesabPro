@echo off
title HesabPro Modern Accounting Suite v3.0
cd /d "%~dp0"
set PYTHONUTF8=1

set "PY_CMD=python"
where python >nul 2>&1
if errorlevel 1 (
    where py >nul 2>&1
    if errorlevel 1 (
        echo ERROR: Python was not found on this system.
        pause
        exit /b 1
    )
    set "PY_CMD=py"
)

if not exist "frontend\fonts\Vazirmatn.woff2" (
    if not exist "frontend\fonts" mkdir "frontend\fonts"
    echo [Font] Caching Vazirmatn Persian font for offline use...
    powershell -NoProfile -Command "try { Invoke-WebRequest -Uri 'https://cdn.jsdelivr.net/gh/rastikerdar/vazirmatn@v33.003/fonts/webfonts/Vazirmatn[wght].woff2' -OutFile 'frontend\fonts\Vazirmatn.woff2' -TimeoutSec 8 } catch {}" >nul 2>&1
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/4] Creating Python virtual environment ^(.venv^)...
    %PY_CMD% -m venv .venv
    if errorlevel 1 (
        echo ERROR: Could not create virtual environment.
        pause
        exit /b 1
    )
    echo [2/4] Installing required packages...
    ".venv\Scripts\python.exe" -m pip install fastapi uvicorn python-multipart cryptography openpyxl
    if errorlevel 1 (
        echo ERROR: Package installation failed. Check internet connection.
        pause
        exit /b 1
    )
    echo [3/4] Installing optional desktop window ^(pywebview^)...
    ".venv\Scripts\python.exe" -m pip install pywebview >nul 2>&1
)

echo [4/4] Starting HesabPro v3.0...
".venv\Scripts\python.exe" main.py
if errorlevel 1 (
    echo.
    echo Program exited with an error. See details above.
    pause
)
