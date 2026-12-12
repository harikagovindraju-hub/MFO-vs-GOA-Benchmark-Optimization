@echo off
start "FastAPI Backend" cmd /k "cd /d "%~dp0" && .\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000"
start "Vite Frontend" cmd /k "cd /d "%~dp0frontend" && set "PATH=C:\Program Files\nodejs;%PATH%" && "C:\Program Files\nodejs\npm.cmd" run dev"
