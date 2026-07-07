@echo off
:: Check for admin rights
net session >nul 2>&1
if %errorLevel% == 0 (
    echo Running with administrator privileges...
    goto :run
) else (
    echo Requesting administrator privileges...
    powershell -Command "Start-Process cmd -ArgumentList '/c cd /d %cd% && %~f0 admin' -Verb RunAs"
    exit /b
)

:run
echo.
echo ================================================
echo   Fixing Firewall for Neo4j Connection
echo ================================================
echo.

:: Get Python path
for /f "tokens=*" %%i in ('where python') do set PYTHON_PATH=%%i

echo Python found at: %PYTHON_PATH%
echo.
echo Adding firewall rules...

:: Add outbound rule for Neo4j port 7687
netsh advfirewall firewall add rule name="Python - Neo4j Outbound" dir=out action=allow program="%PYTHON_PATH%" protocol=TCP remoteport=7687

echo.
echo ================================================
echo   Firewall rules added successfully!
echo ================================================
echo.
echo Press any key to close...
pause >nul
