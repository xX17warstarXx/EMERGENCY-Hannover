@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Installieren.ps1"
if errorlevel 1 (echo [FEHLER] Es wurde keine neue DLL installiert. Details siehe Ausgabe oder 0.78-Build.log.)
pause
