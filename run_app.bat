@echo off
title Library Management System
cd /d "%~dp0"
python main.py
if errorlevel 1 py main.py
pause

