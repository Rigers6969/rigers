@echo off
REM Studies the 5 reference channels of each of the 3 channels (2 top videos each),
REM so every new script and edit follows what works. Takes a while; run it once,
REM then again every month or two.
cd /d "%~dp0"
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat
python playbook.py study "How They Profit"
python playbook.py study "What If Lab"
python playbook.py study "The Forgotten Lab"
pause
