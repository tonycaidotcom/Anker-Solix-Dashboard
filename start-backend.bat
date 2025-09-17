@echo off
echo Starting Anker Solix Monitor Backend...

cd backend

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Starting FastAPI server on http://localhost:8001
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
