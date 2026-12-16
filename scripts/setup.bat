@echo off
rem Creates the Python environment of the program.
setlocal
cd /d "%~dp0..\desktop" || exit /b 1

if not exist ".venv\Scripts\python.exe" (
    echo Creating the Python environment
    py -3 -m venv .venv || goto :failed
)
echo Installing the program
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -e . || goto :failed

echo.
echo Done. DeskNotes can now be started with start.bat.
pause
exit /b 0

:failed
echo.
echo The setup has failed. Python 3.10 or later is required.
pause
exit /b 1
