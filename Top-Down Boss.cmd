@echo off
rem stage shortcut: starts the last build on the stage boss_methyl_picket (made by tools\make_shortcuts.py).
setlocal
cd /d "%~dp0"
if not exist "play\build\ChimeraWing.exe" (
  echo No build yet. Make one with: python tools\export_build.py
  pause
  exit /b 1
)
start "" "play\build\ChimeraWing.exe" -- --stage boss_methyl_picket
