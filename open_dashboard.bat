@echo off
cd /d "%~dp0"
echo Starting YouTube 3-Channel Executive Command Suite on http://127.0.0.1:8744 ...
python autopost\dashboard_server.py --open
if errorlevel 1 pause
