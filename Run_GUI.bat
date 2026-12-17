@echo off
cd /d "%~dp0"
echo Starting Hospital Emergency Manager GUI...
py -3 gui.py
if errorlevel 1 python gui.py
pause
