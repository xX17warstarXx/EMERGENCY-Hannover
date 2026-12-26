@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0PoolFix.ps1"
if errorlevel 1 echo [FEHLER] Siehe Ausgabe.
pause
