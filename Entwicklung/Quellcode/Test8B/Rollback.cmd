@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Modellfix.ps1" -Rollback
if errorlevel 1 echo [FEHLER] Siehe Ausgabe. Sicherung nicht loeschen.
pause
