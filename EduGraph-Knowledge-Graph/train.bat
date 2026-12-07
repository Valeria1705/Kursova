@echo off
cd /d "%~dp0"
if not exist data\bronze\students.csv .venv\Scripts\python -m backend.generate
.venv\Scripts\python -m backend.pipeline || exit /b 1
.venv\Scripts\python -m backend.queries || exit /b 1
.venv\Scripts\python -m ml.train
