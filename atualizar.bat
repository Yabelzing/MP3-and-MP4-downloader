@echo off
cd /d "%~dp0"
echo Atualizando o yt-dlp (resolve a maioria dos links que pararam de funcionar)...
.venv\Scripts\python -m pip install --upgrade yt-dlp
pause
