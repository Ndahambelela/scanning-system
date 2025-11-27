@echo off
echo ============================================
echo STOPPING SERVER AND RECREATING DATABASE
echo ============================================
echo.
echo Step 1: Stopping any running Python processes...
taskkill /F /IM python.exe /T 2>nul
timeout /t 2 /nobreak >nul
echo.
echo Step 2: Deleting old database...
if exist city_police.db (
    del /F city_police.db
    echo Database deleted!
) else (
    echo Database not found (already deleted)
)
echo.
echo Step 3: Starting server with new database...
echo.
python city_police_web.py
