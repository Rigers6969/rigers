@echo off
cd /d "%~dp0"
title Download the viral example videos
echo.
echo This puts the viral example videos into each channel folder:
echo   1_What_If_Lab\videos   2_How_They_Profit\videos   3_The_Forgotten_Lab\videos
echo About 1.5 GB. Videos you already have are skipped.
echo They are ONLY for studying the style. Never upload them or parts of them.
echo.
where python >nul 2>&1 || (echo Python is not installed - get it from python.org and tick "Add python.exe to PATH". & pause & exit /b)
where ffmpeg >nul 2>&1 || echo WARNING: ffmpeg was not found - picture and sound may come as separate files.
rem YouTube downloads need Deno (Clip Factory installs it too)
if exist "%USERPROFILE%\.deno\bin\deno.exe" set "PATH=%PATH%;%USERPROFILE%\.deno\bin"
if exist "%LOCALAPPDATA%\Microsoft\WinGet\Links\deno.exe" set "PATH=%PATH%;%LOCALAPPDATA%\Microsoft\WinGet\Links"
where deno >nul 2>&1 && goto jsok
where node >nul 2>&1 && goto jsok
echo Installing Deno, needed to download from YouTube...
winget install --id DenoLand.Deno -e --accept-source-agreements --accept-package-agreements
set "PATH=%PATH%;%USERPROFILE%\.deno\bin;%LOCALAPPDATA%\Microsoft\WinGet\Links"
:jsok
echo Getting the downloader ready...
python -m pip install -U -q "yt-dlp[default,curl-cffi]" >nul 2>&1
echo.
echo === What If Lab: 14 Shorts ===
if not exist "1_What_If_Lab\videos" mkdir "1_What_If_Lab\videos"
python -m yt_dlp -i --no-playlist -a "1_What_If_Lab\links.txt" -P "1_What_If_Lab\videos" -S "res:1080,ext:mp4:m4a" --merge-output-format mp4 --download-archive "1_What_If_Lab\videos\done.txt" -o "%%(title).80B [%%(id)s].%%(ext)s"
echo.
echo === How They Profit: 11 long videos ===
if not exist "2_How_They_Profit\videos" mkdir "2_How_They_Profit\videos"
python -m yt_dlp -i --no-playlist -a "2_How_They_Profit\links.txt" -P "2_How_They_Profit\videos" -S "res:480,ext:mp4:m4a" --merge-output-format mp4 --download-archive "2_How_They_Profit\videos\done.txt" -o "%%(title).80B [%%(id)s].%%(ext)s"
echo.
echo === The Forgotten Lab: 10 long videos ===
if not exist "3_The_Forgotten_Lab\videos" mkdir "3_The_Forgotten_Lab\videos"
python -m yt_dlp -i --no-playlist -a "3_The_Forgotten_Lab\links.txt" -P "3_The_Forgotten_Lab\videos" -S "res:480,ext:mp4:m4a" --merge-output-format mp4 --download-archive "3_The_Forgotten_Lab\videos\done.txt" -o "%%(title).80B [%%(id)s].%%(ext)s"
echo.
echo Done. The videos are in the "videos" folder inside each channel folder.
echo If some failed, run this again later - it only gets the missing ones.
start "" "%~dp0"
pause
