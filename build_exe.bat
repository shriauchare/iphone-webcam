@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Virtual environment not found. Run setup.bat first.
    pause
    exit /b 1
)

echo Installing/updating PyInstaller...
".venv\Scripts\pip.exe" install pyinstaller
if errorlevel 1 (
    pause
    exit /b 1
)

echo Building PhoneWebcam.exe...
".venv\Scripts\pyinstaller.exe" --noconfirm --onefile --console ^
    --name PhoneWebcam ^
    --add-data "static;static" ^
    --collect-all av ^
    --collect-all aiortc ^
    --collect-all pyvirtualcam ^
    server.py

if errorlevel 1 (
    echo Build failed.
    pause
    exit /b 1
)

echo.
echo ============================================
echo   Build complete!
echo   Output: dist\PhoneWebcam.exe
echo ============================================
pause
