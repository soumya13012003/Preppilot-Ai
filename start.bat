@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    set "PY=.venv\Scripts\python.exe"
) else (
    set "PY=python"
)
echo Starting Personal Exam Preparation AI Agent at http://127.0.0.1:8000 ...
"%PY%" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
