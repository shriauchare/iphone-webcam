@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo   iPhone Webcam - First-Time Windows Setup
echo ============================================
echo.

where python >nul 2>&1
if errorlevel 1 (
    echo [1/4] Python not found. Attempting install via winget...
    winget install --id Python.Python.3.12 -e --source winget
    echo Please close and re-run setup.bat after Python finishes installing.
    pause
    exit /b 1
) else (
    echo [1/4] Python found.
)

if not exist "C:\Program Files\obs-studio\bin\64bit\obs64.exe" (
    echo [2/4] OBS Studio not found ^(needed for OBS Virtual Camera^).
    echo       Installing OBS Studio via winget...
    winget install --id OBSProject.OBSStudio -e --source winget
) else (
    echo [2/4] OBS Studio found.
)

if not exist ".venv\Scripts\python.exe" (
    echo [3/4] Creating Python virtual environment...
    python -m venv .venv
    if errorlevel 1 (
        echo Failed to create virtual environment.
        pause
        exit /b 1
    )
) else (
    echo [3/4] Virtual environment already exists.
)

echo [4/4] Installing required Python packages...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\pip.exe" install -r requirements.txt
if errorlevel 1 (
    echo Failed to install dependencies.
    pause
    exit /b 1
)

echo.
echo ============================================
echo   Setup complete!
echo   Double-click start.bat to run the webcam.
echo ============================================
pause
