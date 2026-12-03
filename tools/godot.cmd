@echo off
rem Windows form of tools/godot.sh: runs the Godot 4.7 console program with any arguments, from the project root.
rem Finds it via %GODOT%, then godot_console or godot on PATH, then the winget install folder.
setlocal
cd /d "%~dp0.."

set "BIN=%GODOT%"
if not defined BIN for %%G in (godot_console.exe godot.exe) do if not defined BIN if not "%%~$PATH:G"=="" set "BIN=%%~$PATH:G"
if not defined BIN for /d %%F in ("%LOCALAPPDATA%\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_*") do (
  for %%E in ("%%~F\Godot_v4.7*_console.exe") do set "BIN=%%~E"
)
if not defined BIN (
  echo Godot 4.7 not found. Install it ^(winget install GodotEngine.GodotEngine^) or set GODOT to the path of godot.exe. 1>&2
  exit /b 1
)
"%BIN%" %*
exit /b %ERRORLEVEL%
