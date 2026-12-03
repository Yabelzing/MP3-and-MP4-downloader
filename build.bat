@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Rode instalar.bat primeiro. & pause & exit /b 1)
echo Instalando ferramentas de build (PyInstaller, Pillow)...
.venv\Scripts\python -m pip install --upgrade pyinstaller pillow yt-dlp imageio-ffmpeg
.venv\Scripts\python build.py
pause
