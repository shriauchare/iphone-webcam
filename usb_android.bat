@echo off
chcp 65001 >nul
cd /d "%~dp0"

set "ADB_EXE=adb"
where adb >nul 2>&1
if errorlevel 1 (
    if exist "%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe" (
        set "ADB_EXE=%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe"
    ) else (
        echo Android Platform Tools ^(adb^) not found.
        echo Install via: winget install Google.PlatformTools
        pause
        exit /b 1
    )
)

echo Forwarding Android USB-C port 8443 to PC...
"%ADB_EXE%" reverse tcp:8443 tcp:8443
if errorlevel 1 (
    echo Make sure your Android phone is connected via USB and USB Debugging is ON.
    pause
    exit /b 1
)

echo.
echo USB forwarding active!
echo Make sure start.bat is running, then open on Android Chrome:
echo   https://localhost:8443/?mode=usb
echo.
pause
