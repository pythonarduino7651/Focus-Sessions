@echo off
REM ============================================================================
REM  build_exe.bat  —  Build FocusSessions.exe (with optional "plugin my data")
REM ============================================================================
REM  Prerequisite: Python 3.10+ from https://python.org  (tick "Add to PATH").
REM  Double-click this file, or run it from a Command Prompt.
REM
REM  It will ASK whether to bundle your existing data into the exe. To skip the
REM  question, pass options after the command:
REM     build_exe.bat --no-data
REM     build_exe.bat --data "C:\Users\me\FocusSessions\data"
REM     build_exe.bat --clean
REM ============================================================================

cd /d "%~dp0"
python build_exe.py %*
echo.
pause
