@echo off
echo ========================================
echo City Police System - Public Access
echo ========================================
echo.
echo Starting Flask server...
start "City Police Flask Server" cmd /k "python city_police_web.py"
timeout /t 5 /nobreak >nul
echo.
echo Starting public tunnel...
echo.
start "City Police Public URL" cmd /k "lt --port 5001"
echo.
echo ========================================
echo Both services are starting...
echo Check the opened windows for:
echo 1. Flask Server Status
echo 2. Your Public URL
echo ========================================
pause
