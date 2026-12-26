@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0PoolFix.ps1" -Rollback
if errorlevel 1 echo [FEHLER] Siehe Ausgabe. Sicherung behalten.
pause
