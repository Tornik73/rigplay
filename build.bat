@echo off
rem Builds dist\RigPlay.exe (one file, no console). Needs Python 3.10+.
cd /d "%~dp0"
python -m pip install -r requirements.txt pyinstaller pillow || goto :fail
python -c "from PIL import Image; Image.open('pwa/icon-512.png').save('pwa/rigplay.ico', sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])" || goto :fail
python -m PyInstaller --noconfirm --clean --onefile --windowed --name RigPlay --icon pwa\rigplay.ico ^
  --add-data "index.html;." --add-data "editor.js;." --add-data "config.json;." ^
  --add-data "pwa;pwa" --add-data "presets;presets" ^
  --collect-submodules winrt --collect-submodules pycaw --collect-submodules comtypes ^
  --exclude-module pyvjoy desktop.py || goto :fail
echo.
echo Built dist\RigPlay.exe
pause
exit /b 0
:fail
echo Build failed.
pause
exit /b 1
