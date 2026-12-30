@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Python-Start.ps1" -PreparePatch
set "RC=%ERRORLEVEL%"
pause
exit /b %RC%
