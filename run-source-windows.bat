@echo off
setlocal enabledelayedexpansion

REM ============================================
REM OpenCode Log Viewer - Windows Source Runner
REM ============================================

for /F %%a in ('echo prompt $E ^| cmd') do set "ESC=%%a"
set "GREEN=%ESC%[92m"
set "YELLOW=%ESC%[93m"
set "RED=%ESC%[91m"
set "BLUE=%ESC%[94m"
set "CYAN=%ESC%[96m"
set "NC=%ESC%[0m"

echo %CYAN%
echo ╔══════════════════════════════════════════════════════════╗
echo ║       OpenCode Log Viewer - Windows Source Runner       ║
echo ╚══════════════════════════════════════════════════════════╝
echo %NC%

echo %BLUE%[INFO]%NC% Working directory: %CD%
echo.

REM Check Python
where python >/dev/null 2>/dev/null
if %ERRORLEVEL% NEQ 0 (
    where python3 >/dev/null 2>/dev/null
    if %ERRORLEVEL% NEQ 0 (
        echo %RED%[ERROR]%NC% Python not found. Install Python 3.6+ from https://python.org
        pause
        exit /b 1
    )
    set PYTHON=python3
) else (
    set PYTHON=python
)
for /f "tokens=*" %%i in ('%PYTHON% --version 2^>^&1') do echo %GREEN%[OK]%NC% %%i

REM Kill any existing server on port 8000
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8000 " 2^>nul') do (
    echo %YELLOW%[CLEANUP]%NC% Killing process on port 8000 (PID: %%a)
    taskkill /F /PID %%a 2>/dev/null
)

REM Extract logs if data/ is empty
if not exist "data\index.json" (
    echo %BLUE%[SETUP]%NC% Extracting OpenCode logs...
    %PYTHON% extract_logs.py
)

echo.
echo %GREEN%[START]%NC% Starting server on http://localhost:8000
echo %BLUE%[NOTE]%NC% Open browser at http://localhost:8000
echo %BLUE%[NOTE]%NC% Press Ctrl+C to stop
echo.

REM Auto-open browser
start "" "http://localhost:8000"

%PYTHON% server.py

endlocal
