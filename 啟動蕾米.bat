@echo off
chcp 65001 >nul
set "PROJECT_DIR=%~dp0"
set "PYTHONW=%PROJECT_DIR%..\.venv\Scripts\pythonw.exe"
set "PYTHON=%PROJECT_DIR%..\.venv\Scripts\python.exe"

if exist "%PYTHONW%" (
    start "" "%PYTHONW%" "%PROJECT_DIR%src\pet.py"
) else if exist "%PYTHON%" (
    start "" "%PYTHON%" "%PROJECT_DIR%src\pet.py"
) else (
    where pythonw >nul 2>nul
    if %errorlevel%==0 (
        start "" pythonw "%PROJECT_DIR%src\pet.py"
    ) else (
        where python >nul 2>nul
        if %errorlevel%==0 (
            start "" python "%PROJECT_DIR%src\pet.py"
        ) else (
            echo 找不到 Python，請安裝 Python 3 或確認專案 .venv 環境存在。
            pause
        )
    )
)