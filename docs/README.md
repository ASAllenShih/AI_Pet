# 照顧員桌寵（PyQt6）

一個常駐桌面的 GIF 桌寵，提供主題設定、定時提醒、輸入計數、剪貼簿轉譯，以及可選用的 Gemini 聊天與圖片問答。

## 環境與啟動

- Windows 10/11
- Python 3.13（64 位元）

在專案根目錄執行：

```powershell
py -3.13(或以上) -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\pet.py
```

使用 `啟動桌寵.bat`。它會依序使用專案內 `.venv`、專案上一層的舊版 `.venv`，最後才嘗試系統 `PATH` 中的 Python，並在背景啟動前檢查 PyQt6。若檢查失敗，視窗會顯示錯誤及安裝指令。若使用系統 Python，請先確認它已安裝 `requirements.txt` 中的依賴。

## 基本操作

| 操作 | 效果 |
| --- | --- |
| 左鍵拖曳 | 移動桌寵；可移至副螢幕 |
| 左鍵單擊 | 隨機播放害羞、思考或驚訝表情，約 2 秒後恢復 |
| 左鍵雙擊 | 在待機與設定面板指定的 GIF 動作間切換 |
| 滑鼠滾輪 | 縮放桌寵，範圍為原始尺寸的 0.5 到 2 倍 |
| 右鍵 | 開啟聊天、定時提醒、設定或退出選單 |

對話氣泡彈出時會依桌寵所在螢幕調整位置，避免超出可用範圍；靠近螢幕右側時會嘗試移到桌寵左側。

## 設定面板

右鍵桌寵並選擇「設定」，可集中調整：

- 對話框、輸入計數器、思考與驚訝符號底色：純白、溫柔米白、柔和淺藍、淡雅嫩綠、粉紅、深色，或使用自選底色。
- 左鍵雙擊動作：待機、害羞、思考、端茶或驚訝。
- 稱呼：未設定時稱「主人」；男性設定稱「你」，女性設定稱「妳」。
- Windows 開機自啟、輸入計數與插圖、剪貼簿網址／十六進制轉譯。
- 重置桌寵位置與大小。

設定會寫入程式旁的 `config/設定.json`；座標偏移使用 `config/座標配置.json`。右鍵選單只保留常用入口。

## 輸入計數與剪貼簿

啟用輸入計數後，程式只累計鍵盤按下與滑鼠點擊次數，不讀取或保存按鍵內容、滑鼠座標。每累計 50 次會播放端茶動作並顯示一張隨機插圖。

剪貼簿轉譯預設關閉，需在設定面板啟用。複製含 `%XX` 的網址或文字，或符合 UTF-8 的純十六進制、`0x`、`\x` 格式內容時，程式會嘗試解碼並在桌寵氣泡顯示結果；點擊氣泡可將完整解碼文字複製回剪貼簿。一般文字不會被改寫。

## 定時提醒

右鍵選擇「定時提醒」，可建立指定時間的一次性／每日鬧鐘，或 1 至 999 分鐘的倒計時；提醒可填寫內容、查看及刪除。尚未完成的提醒會保存於 `config/鬧鐘配置.json`。

## AI 聊天

聊天視窗使用 Gemini 相容的 `generateContent` API，支援文字聊天、圖片與 PDF 問答，以及文件文字分析，請求在背景執行。可將單一檔案拖進聊天室，或按「附件」選取；支援 PNG、JPG、JPEG、BMP、GIF、PDF、DOCX、TXT、MD、CSV、JSON，單檔上限 15 MB。圖片與 PDF 傳送檔案內容，DOCX 與文字檔會抽取文字；不支援的格式不會送出。只有使用 AI 聊天時才需要網路與有效 API 金鑰；空白金鑰不會妨礙桌寵本身啟動。

設定檔範本實際名稱為 `config/AI配置.json.example.txt`。第一次執行會在 `config/` 建立內建預設的 `AI配置.json`；要啟用 AI，先複製範本並編輯金鑰：

```powershell
Copy-Item 'config\AI配置.json.example.txt' 'config\AI配置.json'
```

在新檔填入 `api_key`。`base_url`、文字模型、視覺模型、角色提示詞與對話歷史上限也可在 JSON 中調整。角色預設為語氣溫柔、簡短回應的「照顧員」。請勿分享含真實金鑰的 `AI配置.json`；AI 錯誤紀錄會遮蔽金鑰與 URL 查詢字串。

## 專案內容

```text
src/                桌寵、AI、聊天、鬧鐘、剪貼簿與設定面板
tests/              離線邏輯測試
assets/gif/         待機、害羞、思考、端茶、驚訝五種動畫
assets/pics/        輸入計數達標時隨機顯示的插圖
config/             AI 範本、座標資料與執行時設定
docs/               使用、功能與打包說明
```

詳見 [功能清單](功能清單.md)、[專案架構](專案架構.txt) 與 [分享及打包指南](打包.txt)。分享前請閱讀打包指南並排除個人設定與金鑰。

## 建置 exe

在專案根目錄安裝 PyInstaller 並建置：

```powershell
py -3.13 -m pip install pyinstaller
pyinstaller --clean --noconfirm --onefile --windowed --name "Caregiver-AI-Pet" --add-data "assets;assets" --distpath . --workpath build src/pet.py
```

執行檔會輸出至專案根目錄。發佈時，將 `config/座標配置.json` 與 `config/AI配置.json.example.txt` 放在 exe 旁的 `config/` 子目錄；不要附上自己的 `AI配置.json`。更多安全檢查及收件者操作步驟見 [打包說明](打包.txt)。