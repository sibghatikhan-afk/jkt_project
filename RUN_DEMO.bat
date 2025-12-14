@echo off
echo ========================================
echo  AI SUGGESTION SYSTEM - DEMO LAUNCHER
echo ========================================
echo.

echo Checking Python...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python not found!
    pause
    exit /b 1
)

echo.
echo Setting up demo database...
python setup_demo.py

echo.
echo ========================================
echo  STARTING DEMO PORTALS
echo ========================================
echo.
echo Employee Portal: http://localhost:8501
echo HOD Portal: http://localhost:8502
echo.
echo Press Ctrl+C to stop both portals
echo ========================================
echo.

start "Employee Portal" cmd /k "streamlit run employee_portal.py --server.port 8501"
timeout /t 3
start "HOD Portal" cmd /k "streamlit run hod_portal.py --server.port 8502"

echo.
echo Both portals starting...
echo Check your browser!
echo.
pause
