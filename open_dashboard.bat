@echo off
cd /d "%~dp0"
echo Refreshing live YouTube numbers for all 3 channels...
python autopost\dashboard.py --open
if errorlevel 1 pause
