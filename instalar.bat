@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === Instalando o MP3 e MP4 Downloader ===
where py >nul 2>nul && (set PY=py) || (set PY=python)
%PY% --version >nul 2>nul || (echo Python nao encontrado. Instale em https://www.python.org/downloads/ marcando "Add python.exe to PATH". & pause & exit /b 1)
if not exist .venv %PY% -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install --upgrade -r requirements.txt
echo.
echo Pronto! Agora de dois cliques em iniciar.bat
pause
