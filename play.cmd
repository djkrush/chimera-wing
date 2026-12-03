@echo off
rem Runs the game from source.  play.cmd            the boot scene
rem                              play.cmd <stage id> one stage (from Phase D)
setlocal
cd /d "%~dp0"
if "%~1"=="" (
  call tools\godot.cmd --path .
) else (
  call tools\godot.cmd --path . -- --stage %1
)
exit /b %ERRORLEVEL%
