@echo off
setlocal

cd /d "%~dp0"

if not exist "venv\Scripts\activate.bat" (
    echo Virtual environment not found. Run: python -m venv venv
    exit /b 1
)

call venv\Scripts\activate.bat

echo Installing desktop dependencies...
pip install -r requirements-desktop.txt

echo.
echo Building CompetitorMonitor.exe ...
pyinstaller --noconfirm competitor_monitor.spec

if %ERRORLEVEL% NEQ 0 (
    echo Build failed.
    exit /b %ERRORLEVEL%
)

echo.
echo Done: dist\CompetitorMonitor.exe
echo.
echo First launch creates config in %%APPDATA%%\CompetitorMonitor\.env
echo Add your OPENAI_API_KEY there before using analysis features.

endlocal
