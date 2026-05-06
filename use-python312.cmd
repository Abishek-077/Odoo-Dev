@echo off
set "PYTHON312=C:\Users\techn\AppData\Local\Programs\Python\Python312"

if not exist "%PYTHON312%\python.exe" (
    echo Python 3.12 was not found at:
    echo %PYTHON312%\python.exe
    exit /b 1
)

set "PATH=%PYTHON312%;%PYTHON312%\Scripts;%PATH%"
echo Python 3.12 added to PATH for this Command Prompt.
python --version
