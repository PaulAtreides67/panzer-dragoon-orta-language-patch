@echo off
setlocal
cd /d "%~dp0"

rem Pick a Python 3 launcher.
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
    echo Python 3 is needed: https://www.python.org/downloads/
    pause
    exit /b 1
)

rem Drag default.xbe (or the game folder) onto this file, or type the path when asked.
set "TARGET=%~1"
if "%TARGET%"=="" set /p "TARGET=Path to default.xbe or the game folder: "
set "TARGET=%TARGET:"=%"
if "%TARGET%"=="" (
    echo No path was given. Nothing was changed.
    pause
    exit /b 1
)

%PY% "%~dp0pdo_patch.py" "%TARGET%"
set "RESULT=%ERRORLEVEL%"
echo.
pause
exit /b %RESULT%
