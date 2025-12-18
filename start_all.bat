@echo off
echo ============================================================
echo Starting Agentic RAG - Both Servers
echo ============================================================
echo.
echo Starting LitServe API Server (port 8000)...
start "LitServe API" cmd /k "python server.py"
timeout /t 3 /nobreak >nul
echo.
echo Starting Web Application (port 5000)...
start "Web App" cmd /k "python app.py"
echo.
echo ============================================================
echo Both servers are starting!
echo ============================================================
echo Web UI will be available at: http://localhost:5000
echo LitServe API will be available at: http://localhost:8000
echo.
echo Press any key to close this window (servers will keep running)...
pause >nul


