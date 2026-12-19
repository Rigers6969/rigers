@echo off
REM Checks this PC has everything the channels need. Never shows your keys.
cd /d "%~dp0"
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat
python check_setup.py
pause
