@echo off
echo ========================================
echo City Police System - Firewall Setup
echo HTTPS Configuration
echo ========================================
echo.
echo This script will add firewall rules to allow HTTPS network access.
echo You need to run this as Administrator.
echo.
pause

echo Adding firewall rules for HTTPS ports 5000-5010...

netsh advfirewall firewall add rule name="City Police System - Port 5000" dir=in action=allow protocol=TCP localport=5000
netsh advfirewall firewall add rule name="City Police System - Port 5001" dir=in action=allow protocol=TCP localport=5001
netsh advfirewall firewall add rule name="City Police System - Port 5002" dir=in action=allow protocol=TCP localport=5002
netsh advfirewall firewall add rule name="City Police System - Port 5003" dir=in action=allow protocol=TCP localport=5003
netsh advfirewall firewall add rule name="City Police System - Port 5004" dir=in action=allow protocol=TCP localport=5004
netsh advfirewall firewall add rule name="City Police System - Port 5005" dir=in action=allow protocol=TCP localport=5005
netsh advfirewall firewall add rule name="City Police System - Port 5006" dir=in action=allow protocol=TCP localport=5006
netsh advfirewall firewall add rule name="City Police System - Port 5007" dir=in action=allow protocol=TCP localport=5007
netsh advfirewall firewall add rule name="City Police System - Port 5008" dir=in action=allow protocol=TCP localport=5008
netsh advfirewall firewall add rule name="City Police System - Port 5009" dir=in action=allow protocol=TCP localport=5009
netsh advfirewall firewall add rule name="City Police System - Port 5010" dir=in action=allow protocol=TCP localport=5010

echo.
echo ========================================
echo Firewall rules added successfully!
echo ========================================
echo.
echo You can now access the City Police System from other devices on your network.
echo.
pause
