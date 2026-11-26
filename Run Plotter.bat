
@echo off
setlocal
cd /d "%~dp0"

py --version >nul 2>nul
if not errorlevel 1 (
    set "PYTHON=py"
) else (
    python --version >nul 2>nul
    if errorlevel 1 (
        echo Python was not found. Install Python from https://www.python.org/downloads/ and try again.
        pause
        exit /b 1
    )
    set "PYTHON=python"
)

if not exist ".venv\Scripts\python.exe" (
    echo Preparing the plotting environment. This only happens the first time.
    %PYTHON% -m venv .venv
    if errorlevel 1 goto failed
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto failed
)

".venv\Scripts\python.exe" -m notebook --version >nul 2>nul
if errorlevel 1 (
    echo Installing Jupyter Notebook. This only happens the first time.
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto failed
)

start "" ".venv\Scripts\python.exe" -m notebook "Measurement Plotter Select Files.ipynb"
exit /b

:failed
echo Could not prepare the plotting environment.
pause
exit /b 1
