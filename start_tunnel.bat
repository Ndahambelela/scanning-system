@echo off
cls
echo ============================================================
echo CITY POLICE SYSTEM - PUBLIC ACCESS TUNNEL
echo ============================================================
echo.
echo [1/2] Checking Flask server...
timeout /t 2 /nobreak >nul

netstat -ano | findstr :5001 >nul
if %errorlevel% equ 0 (
    echo [OK] Flask server is running on port 5001
) else (
    echo [ERROR] Flask server is NOT running!
    echo Please run: python city_police_web.py
    pause
    exit /b 1
)

echo.
echo [2/2] Starting public tunnel...
echo.
echo ============================================================
echo YOUR PUBLIC URL WILL APPEAR BELOW:
echo ============================================================
echo.

lt --port 5001

pause
