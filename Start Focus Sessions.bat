@echo off
REM ============================================================
REM  FOCUS SESSIONS  —  one-click desktop launcher (Windows)
REM  Double-click this file. It starts the app server AND opens
REM  Focus Sessions in its own dedicated window (Chrome/Edge
REM  app mode, no tabs, no address bar) — looks like a real
REM  desktop app. Close this window (or press Ctrl+C inside it)
REM  to stop the app.
REM ============================================================

title Focus Sessions

REM --- go to the folder this .bat lives in ---------------------
cd /d "%~dp0"

REM --- make sure Python is on PATH (common install locations) --
set "PATH=%LOCALAPPDATA%\Programs\Python\Python314;%LOCALAPPDATA%\Programs\Python\Python313;%LOCALAPPDATA%\Programs\Python\Python312;C:\Python314;C:\Python313;C:\Python312;%PATH%"

REM --- find a working Python (python, then the py launcher) ----
set "PYCMD="
python -c "import sys" >nul 2>nul
if not errorlevel 1 set "PYCMD=python"
if not defined PYCMD (
    py -3 -c "import sys" >nul 2>nul
    if not errorlevel 1 set "PYCMD=py -3"
)
if not defined PYCMD (
    echo.
    echo [ERROR] Python was not found on your computer.
    echo Install it from https://www.python.org/downloads/
    echo IMPORTANT: on the installer's first screen, tick
    echo "Add python.exe to PATH" before clicking Install Now.
    echo Then double-click this file again.
    echo.
    pause
    exit /b 1
)

REM --- check Flask is installed; install it if missing --------
%PYCMD% -c "import flask" >nul 2>nul
if errorlevel 1 (
    echo [SETUP] Flask not found, installing it now...
    %PYCMD% -m pip install flask
    if errorlevel 1 (
        echo [ERROR] Could not install Flask. Check your internet connection.
        pause
        exit /b 1
    )
)

REM --- start the app (app.py opens the app window itself) ----
echo.
echo  Starting Focus Sessions...
echo  A dedicated app window will open in a moment.
echo  Close this window or press Ctrl+C to stop.
echo.
%PYCMD% app.py

REM --- keep window open if it crashed -------------------------
echo.
echo [STOPPED] Focus Sessions is no longer running.
pause
