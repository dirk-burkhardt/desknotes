@echo off
rem Starts DeskNotes without a console window.
setlocal
set "PYTHON=%~dp0..\desktop\.venv\Scripts\pythonw.exe"
if not exist "%PYTHON%" (
    echo Please run setup.bat first.
    pause
    exit /b 1
)
start "" "%PYTHON%" -m desknotes
