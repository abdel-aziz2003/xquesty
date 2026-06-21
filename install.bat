@echo off
REM ============================================================================
REM  install.bat  -  One-click installer for the XQuesty project (Windows)
REM ----------------------------------------------------------------------------
REM  A new developer clones the repo and double-clicks this file. It:
REM    1. Verifies Python is installed         (stops with a clear error if not)
REM    2. Verifies Node.js + npm are installed  (stops with a clear error if not)
REM    3. Sets up the backend  (venv, pip, requirements, Alembic migrations)
REM    4. Sets up the frontend (npm install)
REM    5. Verifies everything actually installed
REM    6. Prints "Installation completed successfully"
REM
REM  Run by double-clicking, or from a terminal:  install.bat
REM ============================================================================

REM "setlocal" keeps any variables we set inside THIS script (so we don't
REM pollute the user's shell). EnableDelayedExpansion lets us read variables
REM that change inside if/for blocks using the !VAR! syntax.
setlocal EnableDelayedExpansion

REM Make the console title obvious while the install runs.
title XQuesty - Installer

REM --- Resolve project paths -------------------------------------------------
REM %~dp0 = the Drive and Path of THIS .bat file, WITH a trailing backslash.
REM We build absolute paths from it so the script works no matter where it is
REM launched from (double-click, different drive, etc.). Quotes handle the
REM space in "xquesty project".
set "ROOT=%~dp0"
set "BACKEND=%ROOT%backend"
set "FRONTEND=%ROOT%frontend"

REM A flag we flip to 1 if Alembic migrations succeed (checked at the end).
set "MIGRATIONS_OK=0"

echo.
echo ============================================================
echo   XQuesty - Project Installer
echo ============================================================
echo.

REM ============================================================================
REM  STEP 1 - Check that Python is installed
REM ----------------------------------------------------------------------------
REM  We try the "python" command first, then the Windows "py" launcher. If
REM  neither exists we cannot continue, so we print how to fix it and stop.
REM  "where" returns errorlevel 1 when the command is not found; ">nul 2>nul"
REM  hides its normal/error output so our screen stays clean.
REM ============================================================================
echo [1/6] Checking for Python...
set "PYTHON="
where python >nul 2>nul && set "PYTHON=python"
if not defined PYTHON (
    where py >nul 2>nul && set "PYTHON=py"
)
if not defined PYTHON (
    echo.
    echo   [ERROR] Python was not found on this machine.
    echo   XQuesty needs Python 3.12 or newer.
    echo   Install it from https://www.python.org/downloads/windows/
    echo   IMPORTANT: tick "Add Python to PATH" in the installer, then
    echo   re-run install.bat.
    echo.
    goto :fail
)
REM Show the version we found so the developer can confirm it.
for /f "delims=" %%v in ('%PYTHON% --version 2^>^&1') do echo   Found %%v  ^(using "%PYTHON%"^)

REM ============================================================================
REM  STEP 2 - Check that Node.js and npm are installed
REM ----------------------------------------------------------------------------
REM  Node ships npm, but we check both because corrupted installs sometimes
REM  have one without the other.
REM ============================================================================
echo [2/6] Checking for Node.js...
where node >nul 2>nul
if errorlevel 1 (
    echo.
    echo   [ERROR] Node.js was not found on this machine.
    echo   XQuesty's frontend needs Node.js 18 or newer.
    echo   Install the LTS version from https://nodejs.org/ then re-run install.bat.
    echo.
    goto :fail
)
where npm >nul 2>nul
if errorlevel 1 (
    echo.
    echo   [ERROR] npm was not found ^(it normally ships with Node.js^).
    echo   Re-install Node.js LTS from https://nodejs.org/ then re-run install.bat.
    echo.
    goto :fail
)
for /f "delims=" %%v in ('node --version 2^>^&1') do echo   Found Node %%v
for /f "delims=" %%v in ('npm --version 2^>^&1')  do echo   Found npm v%%v

REM ============================================================================
REM  STEP 3 - Backend setup
REM ============================================================================
echo.
echo [3/6] Setting up the backend...

REM Move into the backend folder (this is where requirements.txt, alembic.ini
REM and the "app" package live). "cd /d" changes drive AND directory at once.
cd /d "%BACKEND%" || goto :fail

REM --- 3a. Ensure a .env file exists ---------------------------------------
REM  Migrations and the app read DB credentials from backend\.env, which is
REM  NOT committed to git. On a fresh clone we seed it from .env.example so the
REM  developer has a template to fill in.
if not exist ".env" (
    if exist ".env.example" (
        copy ".env.example" ".env" >nul
        echo   Created backend\.env from .env.example
        echo   ^>^> Edit backend\.env and set DATABASE_URL / DIRECT_URL before
        echo      the database migrations can run.
    ) else (
        echo   [WARN] No backend\.env and no .env.example found - migrations may fail.
    )
)

REM --- 3b. Create the virtual environment if it is missing -----------------
REM  ".venv" isolates this project's Python packages from the rest of the
REM  system. We only create it when the venv's python.exe does not already
REM  exist, so re-running install.bat is fast and safe (idempotent).
if not exist ".venv\Scripts\python.exe" (
    echo   Creating virtual environment ^(.venv^)...
    %PYTHON% -m venv .venv
    if errorlevel 1 (
        echo   [ERROR] Failed to create the virtual environment.
        goto :fail
    )
) else (
    echo   Virtual environment already exists - reusing it.
)

REM --- 3c. Activate the virtual environment --------------------------------
REM  After "call activate.bat", the bare commands "python" and "pip" point at
REM  the venv copies instead of the system ones, for the rest of this script.
call ".venv\Scripts\activate.bat"
if errorlevel 1 (
    echo   [ERROR] Failed to activate the virtual environment.
    goto :fail
)

REM --- 3d. Upgrade pip ------------------------------------------------------
REM  A current pip avoids resolver bugs and "wheel not found" surprises.
echo   Upgrading pip...
python -m pip install --upgrade pip
if errorlevel 1 (
    echo   [ERROR] Failed to upgrade pip.
    goto :fail
)

REM --- 3e. Install backend dependencies ------------------------------------
echo   Installing backend dependencies from requirements.txt...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo   [ERROR] Failed to install backend dependencies.
    goto :fail
)

REM --- 3f. Run database migrations -----------------------------------------
REM  Alembic brings the database schema up to the latest revision. This needs
REM  valid DB credentials in backend\.env. If it fails (e.g. the developer has
REM  not filled in .env yet) we DO NOT abort the whole install - we record the
REM  failure, keep going, and remind them at the end how to finish.
echo   Applying database migrations ^(alembic upgrade head^)...
python -m alembic upgrade head
if errorlevel 1 (
    echo   [WARN] Migrations did not run. Check DATABASE_URL/DIRECT_URL in backend\.env,
    echo          then run:  cd backend ^&^& .venv\Scripts\python.exe -m alembic upgrade head
) else (
    set "MIGRATIONS_OK=1"
    echo   Migrations applied.
)

REM ============================================================================
REM  STEP 4 - Frontend setup
REM ============================================================================
echo.
echo [4/6] Setting up the frontend...

REM Move into the frontend folder (where package.json lives).
cd /d "%FRONTEND%" || goto :fail

REM "npm" is a batch script (npm.cmd), so we MUST prefix it with "call",
REM otherwise control never returns to install.bat and the rest is skipped.
echo   Running npm install ^(this can take a minute^)...
call npm install
if errorlevel 1 (
    echo   [ERROR] npm install failed.
    goto :fail
)

REM ============================================================================
REM  STEP 5 - Verify the installation
REM ----------------------------------------------------------------------------
REM  We don't just trust the steps above - we actively confirm each result.
REM ============================================================================
echo.
echo [5/6] Verifying installation...
cd /d "%BACKEND%" || goto :fail

REM --- 5a. Backend dependencies import cleanly -----------------------------
REM  If the key packages import without error, the venv is good.
python -c "import fastapi, uvicorn, sqlalchemy, alembic" 2>nul
if errorlevel 1 (
    echo   [ERROR] Backend dependencies are missing or broken.
    goto :fail
)
echo   [OK] Backend dependencies installed.

REM --- 5b. Frontend node_modules exists ------------------------------------
if not exist "%FRONTEND%\node_modules" (
    echo   [ERROR] frontend\node_modules was not created.
    goto :fail
)
echo   [OK] Frontend node_modules present.

REM --- 5c. Migrations applied (database is at the latest revision) ----------
REM  "alembic current" prints the DB's revision and appends "(head)" when it
REM  is fully up to date. findstr looks for that marker. We only treat this as
REM  authoritative if step 3f actually managed to talk to the database.
if "!MIGRATIONS_OK!"=="1" (
    python -m alembic current 2>nul | findstr /C:"(head)" >nul
    if errorlevel 1 (
        echo   [WARN] Database is not at the latest migration ^(head^).
    ) else (
        echo   [OK] Database migrations applied ^(at head^).
    )
) else (
    echo   [WARN] Migrations were skipped/failed - configure backend\.env and run
    echo          "alembic upgrade head" to finish database setup.
)

REM ============================================================================
REM  STEP 6 - Done
REM ============================================================================
echo.
echo [6/6] Finishing up...
echo.
echo ============================================================
echo   Installation completed successfully
echo ============================================================
echo.
echo   Next steps:
echo     - Start the backend  : run-backend.bat   ^(http://localhost:8000^)
echo     - Start the frontend : run-frontend.bat  ^(http://localhost:5173^)
echo     - Start BOTH at once : run-all.bat
echo.
if "!MIGRATIONS_OK!"=="0" (
    echo   NOTE: finish the database setup first - edit backend\.env, then run
    echo         "cd backend ^&^& .venv\Scripts\python.exe -m alembic upgrade head".
    echo.
)

REM "endlocal" closes the variable sandbox; "exit /b 0" returns success (0).
endlocal
REM Keep the window open when double-clicked so the summary stays readable.
pause
exit /b 0

REM ============================================================================
REM  :fail  -  Shared failure exit. Any step that cannot continue jumps here.
REM ----------------------------------------------------------------------------
REM  Prints a banner, keeps the window open, and returns a NON-zero exit code
REM  (1) so CI / chained scripts can detect that the install failed.
REM ============================================================================
:fail
echo.
echo ============================================================
echo   Installation FAILED - see the error above.
echo ============================================================
echo.
endlocal
pause
exit /b 1
