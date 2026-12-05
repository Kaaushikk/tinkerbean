@echo off
setlocal
title Tinkerbean - Android Test Phone
cd /d "%~dp0"
echo Opening your Tinkerbean Android test phone...
echo.
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -u scripts\run_android_emulator.py
) else (
    python -u scripts\run_android_emulator.py
)
set "tinkerbean_exit=%ERRORLEVEL%"
echo.
if "%tinkerbean_exit%"=="0" (
    echo Your test phone is ready. Look for the Android Emulator window.
) else (
    echo The test phone could not open. The error is shown above.
)
echo You can close this launcher without closing the Android phone.
echo Press any key to close this launcher.
pause >nul
exit /b %tinkerbean_exit%
