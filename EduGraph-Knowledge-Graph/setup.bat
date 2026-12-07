@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3.12 -m venv .venv
if errorlevel 1 exit /b 1
.venv\Scripts\python -m pip install -r requirements.txt || exit /b 1
pushd frontend
call npm ci || exit /b 1
call npm run build || exit /b 1
popd
if not exist data\gold\metrics.json call train.bat
