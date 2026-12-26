@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Modellfix.ps1"
if errorlevel 1 echo [FEHLER] Siehe Ausgabe. Keine weiteren Dateien aendern.
pause
