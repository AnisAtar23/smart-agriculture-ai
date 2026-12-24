# Smart Agriculture AI Assistant - PowerShell Launcher
Write-Host "===================================================" -ForegroundColor Green
Write-Host "  Smart Agriculture AI Assistant - Local Runner" -ForegroundColor Green
Write-Host "===================================================" -ForegroundColor Green
Write-Host ""

$root = $PSScriptRoot

Write-Host "[1/2] Launching Backend (FastAPI) on port 8000..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\backend'; python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

Write-Host "[2/2] Launching Frontend (Vite + React) on port 5173..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\frontend'; npm run dev -- --host"

Write-Host ""
Write-Host "Both servers launched in new windows!" -ForegroundColor Green
Write-Host "  Web App UI:   http://localhost:5173" -ForegroundColor Yellow
Write-Host "  Backend Docs: http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host ""

