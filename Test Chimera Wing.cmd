@echo off
rem Runs the last exported build at its stage list, where you pick what to test (made by: python tools\export_build.py).
setlocal
cd /d "%~dp0"
if not exist "play\build\ChimeraWing.exe" (
  echo No build yet. Make one with: python tools\export_build.py
  pause
  exit /b 1
)
start "" "play\build\ChimeraWing.exe" %*
