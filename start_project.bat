@echo off
echo ===================================================
echo   Smart Agriculture AI Assistant - Local Server Launcher
echo ===================================================
echo.
echo [1/2] Starting Backend API (FastAPI) on port 8000...
start "Smart Agriculture - Backend" cmd /k "cd backend && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

echo [2/2] Starting Frontend (Vite + React) on port 5173...
start "Smart Agriculture - Frontend" cmd /k "cd frontend && npm run dev -- --host"

echo.
echo ===================================================
echo   Both services are starting!
echo.
echo   - Web App UI:   http://localhost:5173
echo   - Backend Docs: http://localhost:8000/docs
echo ===================================================
echo.
pause

