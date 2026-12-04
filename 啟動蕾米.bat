@echo off
REM [AI-NOTE][功能區塊] 啟動環境設定：切換 UTF-8 編碼並指定上一層 .venv 的 pythonw／python 路徑
chcp 65001 >nul
set "PROJECT_DIR=%~dp0"
set "PYTHONW=%PROJECT_DIR%..\.venv\Scripts\pythonw.exe"
set "PYTHON=%PROJECT_DIR%..\.venv\Scripts\python.exe"

REM [AI-NOTE][功能區塊] Python 解譯器依序探測與背景啟動：優先使用上層 .venv（無黑窗 pythonw 優先），其次退回系統 PATH 執行 src\pet.py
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