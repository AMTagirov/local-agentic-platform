@echo off
cd /d C:\Users\User\Projects\local-agentic-platform

echo [1/4] Cleaning knowledge base...
curl.exe -s -X DELETE http://localhost:6333/collections/knowledge_base >nul

echo [2/4] Stopping Basalt...
taskkill /IM basalt.exe /F >nul 2>&1
timeout /t 3 /nobreak >nul

echo [3/4] Running ingest...
set PYTHONPATH=C:\Users\User\Projects\local-agentic-platform
set PDF=C:\Users\User\Projects\local-agentic-platform\output\pdf\rag_test_document.pdf
C:\Users\User\Projects\local-agentic-platform\.venv\Scripts\python.exe scripts\ingest.py "%PDF%"

echo [4/4] Starting Basalt...
start "" "C:\Users\User\Desktop\qwen4_basalt.bat"

echo Done. See output above.
pause