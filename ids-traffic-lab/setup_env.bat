@echo off
setlocal
cd /d "%~dp0"

py -3.12 --version >nul 2>&1
if errorlevel 1 (
    echo Python 3.12 is not available through the Windows Python Launcher.
    echo Run: py -0p
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Creating virtual environment .venv
    py -3.12 -m venv .venv
    if errorlevel 1 goto :error
) else (
    echo [1/3] Using existing virtual environment .venv
)

set "VENV_PYTHON=%CD%\.venv\Scripts\python.exe"

echo [2/3] Installing dependencies
"%VENV_PYTHON%" -m pip install --upgrade pip
if errorlevel 1 goto :error
"%VENV_PYTHON%" -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo [3/3] Registering Jupyter kernel
"%VENV_PYTHON%" -m ipykernel install --user --name network-traffic-ids-lab --display-name "Python 3.12 (IDS Lab)"
if errorlevel 1 goto :error

echo.
echo Environment setup completed. Start JupyterLab with:
echo .venv\Scripts\python.exe -m jupyter lab
exit /b 0

:error
echo.
echo Environment setup failed. Check the error messages above.
exit /b 1
