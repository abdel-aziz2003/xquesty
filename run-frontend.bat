@echo off
REM ============================================================
REM  run-frontend.bat  -  Starts the XQuesty React (Vite) app
REM ============================================================

REM Move into the frontend folder (where package.json lives).
REM %~dp0 = folder of this script; quotes handle the space in the path.
cd /d "%~dp0frontend"

echo.
echo === XQuesty Frontend ===
echo Starting Vite dev server on http://localhost:5173
echo Press CTRL+C to stop.
echo.

REM "npm run dev" runs the "dev" script from package.json, which is
REM "vite". Vite serves the React app with hot module reloading.
call npm run dev

REM If the server exits, keep the window so any error stays visible.
pause
