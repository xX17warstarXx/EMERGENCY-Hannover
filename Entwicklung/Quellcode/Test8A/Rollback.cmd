@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Rollback.ps1"
if errorlevel 1 echo [FEHLER] Rollback nicht durchgefuehrt.
pause
