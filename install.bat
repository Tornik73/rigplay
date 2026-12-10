@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt
echo.
echo --- check ---
python media.py
python mixer.py
pause
