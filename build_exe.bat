@echo off
title HesabPro Portable EXE Builder
cd /d "%~dp0"
set PYTHONUTF8=1

if not exist ".venv\Scripts\python.exe" (
    echo Please run run.bat once first to create .venv and install dependencies.
    pause
    exit /b 1
)

echo [1/3] Installing PyInstaller...
".venv\Scripts\python.exe" -m pip install pyinstaller
if errorlevel 1 (
    echo ERROR: Failed to install PyInstaller.
    pause
    exit /b 1
)

echo [2/3] Building portable HesabPro executable ^(excludes license_admin^)...
".venv\Scripts\pyinstaller.exe" --noconfirm --clean ^
  --name "HesabPro" ^
  --windowed ^
  --add-data "frontend;frontend" ^
  --hidden-import "uvicorn.logging" ^
  --hidden-import "uvicorn.loops" ^
  --hidden-import "uvicorn.loops.auto" ^
  --hidden-import "uvicorn.protocols" ^
  --hidden-import "uvicorn.protocols.http" ^
  --hidden-import "uvicorn.protocols.http.auto" ^
  --hidden-import "uvicorn.lifespan" ^
  --hidden-import "uvicorn.lifespan.on" ^
  --hidden-import "cryptography.hazmat.primitives.asymmetric.ed25519" ^
  main.py

if errorlevel 1 (
    echo ERROR: Build failed.
    pause
    exit /b 1
)

echo [3/3] Preparing customer delivery folder dist\HesabPro ...
copy /Y config.json "dist\HesabPro\config.json" >nul
mkdir "dist\HesabPro\data\backups" 2>nul

echo.
echo ============================================================
echo   BUILD COMPLETE!
echo   Customer ready folder: dist\HesabPro\
echo   SECURITY: NEVER copy the license_admin folder to customers.
echo ============================================================
pause
