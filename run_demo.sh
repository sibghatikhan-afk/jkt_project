#!/bin/bash

echo "========================================"
echo " AI SUGGESTION SYSTEM - DEMO LAUNCHER"
echo "========================================"
echo

echo "Checking Python..."
python3 --version || python --version

echo
echo "Setting up demo database..."
python3 setup_demo.py || python setup_demo.py

echo
echo "========================================"
echo " STARTING DEMO PORTALS"
echo "========================================"
echo
echo "Employee Portal: http://localhost:8501"
echo "HOD Portal: http://localhost:8502"
echo
echo "Press Ctrl+C to stop"
echo "========================================"
echo

# Start both portals in background
streamlit run employee_portal.py --server.port 8501 &
sleep 3
streamlit run hod_portal.py --server.port 8502 &

wait
