@echo off
cd /d "%~dp0"

if not exist "venv\Scripts\uvicorn.exe" (
    echo Virtual environment not found. Run: python -m venv venv
    echo Then: venv\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)

echo Starting server at http://localhost:8000
start "" "http://localhost:8000"
call venv\Scripts\uvicorn.exe app.main:app --reload --host 127.0.0.1 --port 8000
