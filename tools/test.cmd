@echo off
rem Windows form of tools/test.sh: the full suite. Read the last line: RESULT: PASS, FAIL or HUNG.
setlocal
cd /d "%~dp0.."
python tools\test_fast.py --full %*
exit /b %ERRORLEVEL%
