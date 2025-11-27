@echo off
echo ========================================
echo City Police System - Mobile Access Fix
echo ========================================
echo.
echo This script will fix mobile/network access issues.
echo You MUST run this as Administrator!
echo.
pause

echo.
echo [Step 1/3] Removing old firewall rules...
echo ========================================
netsh advfirewall firewall delete rule name="City Police System - Port 5000" >nul 2>&1
netsh advfirewall firewall delete rule name="City Police System - Port 5001" >nul 2>&1
netsh advfirewall firewall delete rule name="City Police System - Port 5002" >nul 2>&1
netsh advfirewall firewall delete rule name="City Police System - Port 5003" >nul 2>&1
netsh advfirewall firewall delete rule name="City Police System - Port 5004" >nul 2>&1
netsh advfirewall firewall delete rule name="City Police System - Port 5005" >nul 2>&1
netsh advfirewall firewall delete rule name="City Police HTTPS - Port 5000" >nul 2>&1
netsh advfirewall firewall delete rule name="City Police HTTPS - Port 5001" >nul 2>&1
netsh advfirewall firewall delete rule name="City Police HTTPS - Port 5002" >nul 2>&1
netsh advfirewall firewall delete rule name="City Police HTTPS - Port 5003" >nul 2>&1
netsh advfirewall firewall delete rule name="City Police HTTPS - Port 5004" >nul 2>&1
netsh advfirewall firewall delete rule name="City Police HTTPS - Port 5005" >nul 2>&1
echo Done!

echo.
echo [Step 2/3] Adding new firewall rules for HTTPS...
echo ========================================
netsh advfirewall firewall add rule name="City Police HTTPS - Port 5000" dir=in action=allow protocol=TCP localport=5000 profile=any
netsh advfirewall firewall add rule name="City Police HTTPS - Port 5001" dir=in action=allow protocol=TCP localport=5001 profile=any
netsh advfirewall firewall add rule name="City Police HTTPS - Port 5002" dir=in action=allow protocol=TCP localport=5002 profile=any
netsh advfirewall firewall add rule name="City Police HTTPS - Port 5003" dir=in action=allow protocol=TCP localport=5003 profile=any
netsh advfirewall firewall add rule name="City Police HTTPS - Port 5004" dir=in action=allow protocol=TCP localport=5004 profile=any
netsh advfirewall firewall add rule name="City Police HTTPS - Port 5005" dir=in action=allow protocol=TCP localport=5005 profile=any
netsh advfirewall firewall add rule name="City Police HTTPS - Port 8000" dir=in action=allow protocol=TCP localport=8000 profile=any
netsh advfirewall firewall add rule name="City Police HTTPS - Port 3000" dir=in action=allow protocol=TCP localport=3000 profile=any
netsh advfirewall firewall add rule name="City Police HTTPS - Port 8080" dir=in action=allow protocol=TCP localport=8080 profile=any
netsh advfirewall firewall add rule name="City Police HTTPS - Port 9000" dir=in action=allow protocol=TCP localport=9000 profile=any
echo Done!

echo.
echo [Step 3/3] Allowing Python through firewall...
echo ========================================
netsh advfirewall firewall add rule name="Python - City Police System" dir=in action=allow program="%SystemRoot%\py.exe" enable=yes profile=any >nul 2>&1
netsh advfirewall firewall add rule name="Python3 - City Police System" dir=in action=allow program="C:\Python313\python.exe" enable=yes profile=any >nul 2>&1
netsh advfirewall firewall add rule name="Python - City Police System (AppData)" dir=in action=allow program="%LOCALAPPDATA%\Programs\Python\Python313\python.exe" enable=yes profile=any >nul 2>&1

REM Try to find Python installation
for /f "tokens=*" %%i in ('where python 2^>nul') do (
    echo Allowing: %%i
    netsh advfirewall firewall add rule name="Python - City Police (%%i)" dir=in action=allow program="%%i" enable=yes profile=any >nul 2>&1
)
echo Done!

echo.
echo ========================================
echo Firewall Configuration Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Make sure your phone is on the SAME WiFi network
echo 2. Start the server: python city_police_web.py
echo 3. Note the network IP address shown (e.g., 192.168.1.201)
echo 4. On your phone, open browser and go to: https://[IP]:5001
echo    Example: https://192.168.1.201:5001
echo.
echo IMPORTANT - On your phone:
echo - You will see a security warning (self-signed certificate)
echo - Tap "Advanced" or "Show Details"
echo - Tap "Proceed" or "Visit this website"
echo - This is SAFE for your local network
echo.
echo ========================================
echo.
pause
