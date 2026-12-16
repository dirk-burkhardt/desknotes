@echo off
rem Builds the Windows installer in the folder "export".
setlocal
cd /d "%~dp0.." || exit /b 1
set "PYTHON=desktop\.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
    echo Please run setup.bat first.
    pause
    exit /b 1
)
echo Installing the build tools
"%PYTHON%" -m pip install --disable-pip-version-check -q -e "desktop[build]" || goto :failed
"%PYTHON%" tools\build_installer.py || goto :failed
pause
exit /b 0

:failed
echo.
echo The installer was not created.
pause
exit /b 1
