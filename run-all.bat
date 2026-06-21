@echo off
REM ============================================================
REM  run-all.bat  -  One-click startup for the WHOLE project
REM  Opens the backend and the frontend in TWO separate windows.
REM ============================================================

echo Launching XQuesty (backend + frontend) in separate windows...

REM The "start" command opens a NEW window and returns immediately,
REM so both servers run at the same time, each in its own console.
REM
REM Syntax:  start "WINDOW_TITLE" PROGRAM [args]
REM   "XQuesty Backend"  -> the title shown in the new window's title bar
REM   cmd /k "..."       -> open a command prompt that RUNS the script
REM                         and stays open afterwards (/k = keep).
REM %~dp0 expands to this script's folder so the paths are absolute.

start "XQuesty Backend"  cmd /k "%~dp0run-backend.bat"
start "XQuesty Frontend" cmd /k "%~dp0run-frontend.bat"

echo.
echo Two windows should now be opening:
echo   - Backend : http://localhost:8000  (docs at /docs)
echo   - Frontend: http://localhost:5173
echo.
echo You can close THIS window; the two server windows keep running.
