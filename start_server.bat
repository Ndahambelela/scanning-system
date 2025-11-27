@echo off
echo Stopping any existing Python processes...
taskkill /F /IM python.exe /T >nul 2>&1

echo Starting City Police System...
start "" cmd /k "python -m city_police_web"

timeout /t 5 /nobreak >nul

setlocal enabledelayedexpansion
set PORT=5001

:retry
    echo Attempting to start ngrok on port %PORT%...
    start "" "%LOCALAPPDATA%\ngrok\ngrok.exe" http %PORT% --log=stdout
    
    timeout /t 5 /nobreak >nul
    
    echo.
    echo ========================================
    echo  CITY POLICE SYSTEM - NGROK TUNNEL
    echo ========================================
    echo Local:    http://localhost:%PORT%
    echo Network:  http://%COMPUTERNAME%.local:%PORT%
    echo.
    echo Open http://127.0.0.1:4040 to view ngrok dashboard
    echo.
    echo Press Ctrl+C in this window to stop the server
    echo ========================================
    echo.
    echo "If the URL doesn't work, check the ngrok dashboard at http://127.0.0.1:4040"
    echo "Make sure your phone is on the same network as this computer"
    echo.
    pause
