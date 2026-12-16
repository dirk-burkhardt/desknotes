@echo off
rem Removes the automatic start of the current user. Notes are not deleted.
setlocal
set "PYTHON=%~dp0..\desktop\.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
    echo The Python environment was not found.
    pause
    exit /b 1
)
"%PYTHON%" -m desknotes unregister
pause
