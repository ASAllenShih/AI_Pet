照顧員桌寵：分享與打包指南
============================

本文件涵蓋原始碼分享、Windows exe 建置，以及收件者的安裝方式。所有命令均以專案根目錄（包含 src/、assets/、config/、docs/、requirements.txt 的資料夾）為工作目錄。

一、分享原始碼

建議只提供下列程式與必要資源：
- src/、tests/、assets/、docs/
- requirements.txt
- config/offsets.json
- config/ai_config.example.json（AI 設定範本，不含金鑰）
- start_pet.bat（可選；這是本機啟動捷徑，收件者仍應依本文件建立自己的虛擬環境）

分享前確認 `assets/gif/` 含待機、害羞、思考、端茶、驚訝五個 GIF，`assets/pics/` 含計數獎勵插圖。散布素材前，請先確認有權利分享。

二、不可分享的資料

- `config/ai_config.json`：含個人 API 金鑰。範本檔是 `config/ai_config.example.json`，兩者不可混淆。
- `config/user.json`、`config/settings.json`、`config/alarms.json`：個人稱呼、位置、偏好和提醒資料。
- `error.txt`、`error_log.txt`：可能包含本機路徑、端點、模型或回應錯誤資訊；分享前應檢查並遮蔽個資。AI 日誌會遮蔽 API 金鑰與 URL 查詢字串，但仍應人工檢查。
- `.venv/`、`__pycache__/`、`*.pyc`、`build/`、`dist/`：本機環境、快取或建置產物；除 exe 發佈目錄外不應放入原始碼包。
- `.git/`：只有在確認提交歷史未曾包含金鑰或個資後才分享。

不要壓縮或上傳整個工作區；只從專案根目錄選取需要的檔案。工作區外的設定或虛擬環境不屬於可分享內容。

三、Windows 建置 exe

建議使用 Python 3.13 64 位元。先移除舊版或不同 Python 版本建立的 `.venv313` 建置環境（若重建環境時需要），避免 PyInstaller 誤用 Python 3.15 等不受支援的執行環境。於專案根目錄建立獨立環境、安裝依賴及 PyInstaller：

    py -3.13 -m venv .venv313
    .\.venv313\Scripts\python.exe -m pip install --upgrade pip
    .\.venv313\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv313\Scripts\python.exe -m pip install pyinstaller

確認環境確實是 Python 3.13：

    .\.venv313\Scripts\python.exe --version

建置前可刪除舊的 exe、spec、工作目錄及發佈目錄，避免使用舊產物：

    Remove-Item .\Caregiver-AI-Pet.exe, .\Caregiver-AI-Pet.spec -ErrorAction SilentlyContinue
    Remove-Item build, dist -Recurse -Force -ErrorAction SilentlyContinue

建置單檔、無主控台視窗版本。`openai-agents`、`openai` 與 `httpx` 的資料檔會由下列參數收集；若省略，程式可能在啟動時因找不到套件內的 Markdown prompt 等資源而立即退出：

    .\.venv313\Scripts\pyinstaller.exe --clean --noconfirm --onefile --windowed --name "Caregiver-AI-Pet" --collect-all agents --collect-all openai --collect-all httpx --add-data "assets;assets" --distpath . --workpath build src/pet.py

exe 會輸出在專案根目錄。建立發佈資料夾時，至少放入：
- `Caregiver-AI-Pet.exe`
- `config/offsets.json`
- `config/ai_config.example.json`

`config/` 必須位於 exe 旁邊。程式第一次執行會在此目錄建立個人設定；若收件者要使用 AI，請由範本複製出自己的 `ai_config.json` 並填入金鑰。不要把自己的 `ai_config.json` 放進發佈資料夾。發佈前先在乾淨資料夾測試完整內容，確認 GIF、插圖與設定檔都可載入。

四、收件者操作

A. 原始碼版本

1. 解壓縮到一般資料夾，確認 `src/pet.py`、`requirements.txt`、`assets/gif/`、`assets/pics/` 和 `config/` 都在專案結構內。
2. 安裝 Python 3.13 64 位元並啟用 Python Launcher（`py`）。
3. 在專案根目錄開啟 PowerShell，建立虛擬環境並安裝依賴：

       py -3.13 -m venv .venv313
       .\.venv313\Scripts\python.exe -m pip install -r requirements.txt

4. 啟動程式：

       .\.venv313\Scripts\python.exe src\pet.py

5. 初次使用可設定稱呼；不使用 AI 聊天時不需要 API 金鑰。
6. 要使用 AI 時，執行以下命令建立個人設定，再自行編輯 JSON 的 `api_key`：

       Copy-Item 'config\ai_config.example.json' 'config\ai_config.json'

B. exe 版本

1. 解壓縮完整發佈資料夾至有寫入權限的位置，不要只抽出 exe。
2. 確認 exe 旁有 `config/offsets.json` 與 `config/ai_config.example.json`。
3. 雙擊 `Caregiver-AI-Pet.exe`。正常使用不必安裝 Python。
4. 要使用 AI 時，於發佈資料夾的 PowerShell 執行：

       Copy-Item 'config\ai_config.example.json' 'config\ai_config.json'

   編輯新檔填入自己的金鑰後重新啟動程式。金鑰只應保存在自己的電腦。
5. 若 Windows 顯示 SmartScreen 或未知發行者警告，請先確認檔案來源與完整性，再自行判斷是否執行。

五、常見問題

- 找不到 `py`：重新安裝 Python 3.13 並啟用 Python Launcher，或改用安裝路徑中的 `python.exe`。
- 缺少套件：在專案根目錄重新執行 `.\.venv313\Scripts\python.exe -m pip install -r requirements.txt`；若環境損毀，可刪除 `.venv313` 後重新建立。
- 建置環境顯示 Python 3.15 或更高版本：不要沿用舊 `.venv`；依第三節使用 `py -3.13` 建立 `.venv313`。
- exe 立即退出，控制台除錯版本顯示 `FileNotFoundError` 且路徑包含 `agents\sandbox\memory\prompts\*.md`：原始打包命令未收集 `openai-agents` 資料檔。請使用第三節的 `--collect-all agents --collect-all openai --collect-all httpx` 重新建置。
- exe 缺少素材或設定：重新解壓完整發佈資料夾，確認 `assets` 已隨建置打包，且 exe 旁的 `config/` 資料夾存在。
- 桌寵可啟動但 AI 不可用：確認 `config/ai_config.json` 存在、`api_key` 有效、`base_url` 使用相容端點（Gemini 請使用 `https://generativelanguage.googleapis.com/v1beta/openai`），且電腦可連線到設定的 API。
