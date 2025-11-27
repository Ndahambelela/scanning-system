@echo off
echo ========================================
echo City Police System - HTTPS Setup
echo ========================================
echo.
echo This script will:
echo 1. Install required packages
echo 2. Generate SSL certificates
echo 3. Configure Windows Firewall
echo.
echo You need to run this as Administrator.
echo.
pause

echo.
echo [1/3] Installing required packages...
echo ========================================
pip install pyopenssl
if %errorlevel% neq 0 (
    echo Error installing pyopenssl
    pause
    exit /b 1
)

echo.
echo [2/3] Generating SSL certificates...
echo ========================================
python generate_ssl_cert.py
if %errorlevel% neq 0 (
    echo Error generating certificates
    pause
    exit /b 1
)

echo.
echo [3/3] Configuring Windows Firewall...
echo ========================================
netsh advfirewall firewall add rule name="City Police HTTPS - Port 5000" dir=in action=allow protocol=TCP localport=5000
netsh advfirewall firewall add rule name="City Police HTTPS - Port 5001" dir=in action=allow protocol=TCP localport=5001
netsh advfirewall firewall add rule name="City Police HTTPS - Port 5002" dir=in action=allow protocol=TCP localport=5002
netsh advfirewall firewall add rule name="City Police HTTPS - Port 5003" dir=in action=allow protocol=TCP localport=5003
netsh advfirewall firewall add rule name="City Police HTTPS - Port 5004" dir=in action=allow protocol=TCP localport=5004
netsh advfirewall firewall add rule name="City Police HTTPS - Port 5005" dir=in action=allow protocol=TCP localport=5005

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Run: python city_police_web.py
echo 2. Access via: https://localhost:5001
echo 3. Accept the browser security warning
echo.
echo For network access from other devices:
echo - Use the IP address shown in the console
echo - Example: https://192.168.1.100:5001
echo.
echo Read HTTPS_SETUP_GUIDE.md for detailed instructions.
echo.
pause
