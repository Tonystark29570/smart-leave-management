@echo off
title Smart Leave System - Server
cd /d "c:\Users\SIVA\Desktop\PROJECTS\Smart leave"
echo Starting Smart Leave Management System...
echo Website will open at: http://127.0.0.1:5000
echo.
start "" "http://127.0.0.1:5000"
python run.py
pause
