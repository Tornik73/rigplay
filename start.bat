@echo off
cd /d "%~dp0"
:loop
python server.py %*
if %errorlevel%==3 goto loop
pause
