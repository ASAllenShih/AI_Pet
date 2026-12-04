@echo off
setlocal
REM [AI-NOTE][功能區塊] 啟動環境設定：使用批次檔所在目錄定位專案與虛擬環境
chcp 65001 >nul
set "PROJECT_DIR=%~dp0"
set "PYTHON=%PROJECT_DIR%.venv\Scripts\python.exe"
set "PYTHONW=%PROJECT_DIR%.venv\Scripts\pythonw.exe"

REM 保留舊版使用的上一層虛擬環境作為相容後備。
if not exist "%PYTHON%" (
    set "PYTHON=%PROJECT_DIR%..\.venv\Scripts\python.exe"
    set "PYTHONW=%PROJECT_DIR%..\.venv\Scripts\pythonw.exe"
)

REM 最後才使用系統 PATH 中的 Python。
if not exist "%PYTHON%" (
    where python >nul 2>nul
    if errorlevel 1 goto :no_python
    set "PYTHON=python"
    set "PYTHONW=pythonw"
)

REM 在隱藏主控台啟動前確認 Python 環境可匯入 PyQt6。
"%PYTHON%" -c "import PyQt6" >nul 2>nul
if errorlevel 1 goto :missing_pyqt

if exist "%PYTHONW%" (
    start "" "%PYTHONW%" "%PROJECT_DIR%src\pet.py"
    exit /b 0
)

where pythonw >nul 2>nul
if not errorlevel 1 (
    pythonw -c "import PyQt6" >nul 2>nul
    if not errorlevel 1 (
        start "" pythonw "%PROJECT_DIR%src\pet.py"
        exit /b 0
    )
)

start "" "%PYTHON%" "%PROJECT_DIR%src\pet.py"
exit /b 0

:no_python
echo 找不到 Python。請安裝 Python 3.13，或依 README 在專案目錄建立 .venv。
echo.
echo 建立環境並安裝依賴：
echo   py -3.13 -m venv .venv
echo   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
goto :finish_with_error

:missing_pyqt
echo 找到 Python，但此環境無法匯入 PyQt6，桌寵因此無法啟動。
echo 請在專案根目錄執行：
echo   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
echo.
echo Python 詳細錯誤：
"%PYTHON%" -c "import PyQt6"

:finish_with_error
echo.
pause
exit /b 1