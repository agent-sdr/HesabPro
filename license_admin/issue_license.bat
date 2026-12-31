@echo off
title HesabPro Offline License Issuer
cd /d "%~dp0.."
set PYTHONUTF8=1
chcp 65001 >nul

if not exist ".venv\Scripts\python.exe" (
    echo Please run run.bat once first so .venv is created.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" license_admin\license_generator.py
echo.
pause
