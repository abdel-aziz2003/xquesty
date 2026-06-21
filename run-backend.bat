@echo off
REM ============================================================
REM  run-backend.bat  -  Starts the XQuesty FastAPI backend
REM ============================================================

REM "@echo off" hides each command from being printed; we only
REM want to see program output, not the commands themselves.

REM %~dp0 = the Drive and Path of THIS .bat file (with trailing \).
REM "cd /d" changes drive AND directory in one go. We move into the
REM backend folder so Python can find the "app" package. Quotes handle
REM the space in "xquesty project".
cd /d "%~dp0backend"

REM Activate the project's virtual environment so we use the Python
REM 3.12 interpreter and the packages we installed (fastapi, uvicorn...).
call ".venv\Scripts\activate.bat"

echo.
echo === XQuesty Backend ===
echo Starting FastAPI on http://localhost:8000
echo Swagger docs at      http://localhost:8000/docs
echo Press CTRL+C to stop.
echo.

REM Launch the ASGI server.
REM   app.main:app  -> in package app, file main.py, the variable "app"
REM   --reload      -> auto-restart when you edit a .py file (dev only)
REM   --port 8000   -> serve on port 8000
uvicorn app.main:app --reload --port 8000

REM Keep the window open if uvicorn exits (e.g. on an error) so you can
REM read the message instead of the window vanishing.
pause
