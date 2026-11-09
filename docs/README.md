# 小蕾米桌寵（原始碼版 · PyQt6）

技術棧：Python 3.13 + PyQt6，可用 PyInstaller 打包釋出。

## 為什麼用 PyQt6 而不是 PyQt5？

原版用 PyQt5（Qt 5.15.2）。在較新的 Windows 11 系統上，Qt 5.15.2 會出現
**"無法初始化 Qt 平臺外掛"** 而無法啟動（本機已驗證：原版 exe 與 pip 的 PyQt5
都會崩潰，而 Qt 6.11 完全正常）。因此本原始碼版已遷移到 PyQt6，API 與 Qt5 幾乎一致。

## 執行

```bash
pip install -r requirements.txt
python src/pet.py
```

依賴：`PyQt6`（介面）、`pynput`（僅計算鍵盤與滑鼠按下次數，不記錄輸入內容）。

## 操作

| 操作 | 效果 |
| --- | --- |
| 左鍵拖拽 | 移動桌寵位置 |
| 左鍵單擊 | 隨機表情互動（得意/思考/期待），2 秒後恢復 |
| 左鍵雙擊 | 在待機狀態與選定的「雙擊動作」之間切換（可自選動作） |
| 滑鼠滾輪 | 縮放大小（0.5x ~ 2x） |
| 輸入計數 | 黑字顯示目前次數；鍵盤按下與滑鼠點擊累計 50 次後播放繪圖 GIF 並顯示一張插圖，只計次、不記錄輸入內容 |
| 右鍵選單 | 聊天 / 定時提醒 / 重置位置和大小 / 開機自啟 / 雙擊動作 / 輸入計數開關 / 更換稱呼 / 退出 |

### 右鍵選單

- **開機自啟**：勾選後 Windows 開機自動啟動（寫登錄檔 `HKCU\...\Run`）
- **雙擊動作**：自選雙擊時要播放的 GIF（待機/得意/思考/拿筆待機/期待/連續繪製/間歇繪製）
- **更換稱呼（性別）**：男「我的共犯先生」/ 女「我的共犯小姐」

## AI 聊天

程式使用 Gemini 原生 `generateContent` API。倉庫只提交 `config/AI配置.json.example`（不含金鑰），
首次執行若沒有 `config/AI配置.json` 會自動從該示例生成；文字與圖片問答預設使用 `gemini-3.5-flash`。
回覆語言會配合提問：繁體中文提問以繁體中文回答，英文提問以英文回答。

```json
{
  "base_url": "https://generativelanguage.googleapis.com/v1beta",
  "api_key": "你的 key",
  "model": "gemini-3.5-flash",
  "vision_model": "gemini-3.5-flash",
  "system_prompt": "繁體中文提問以繁體中文回答，英文提問以英文回答。",
  "max_history": 10
}
```

1. 到 Google AI Studio 取得 Gemini API 金鑰，複製 `config/AI配置.json.example` 為 `config/AI配置.json` 並填入 `api_key`；
2. 右鍵桌寵 → **和小蕾米聊天**，回車傳送問題；
3. 回覆時桌寵上方會彈出短氣泡，點選氣泡可開啟完整聊天視窗；
4. 點聊天視窗裡的 **圖片** 按鈕可上傳題目截圖，蕾米會呼叫 `vision_model` 看圖解題；
5. 全部走標準庫 `urllib`，無需額外安裝依賴，回答不會阻塞介面。

> 首次啟動會彈窗詢問你的性別，稱謂隨性別變化（男「先生」/女「小姐」），
> 存於 `config/使用者.json`，可隨時在右鍵選單「更換稱呼（性別）」裡修改。

## 保護你的 API Key

`config/AI配置.json`、`config/使用者.json`、`config/設定.json`、`config/鬧鐘配置.json` 等個人資料已列入
`.gitignore`，**不要提交真實 key 到倉庫**。開源自用即可：本地保留真實
`config/AI配置.json`，倉庫裡只帶 `config/AI配置.json.example`。

## 目錄結構

```
src/                桌寵程式模組與入口 src/pet.py
tests/              離線邏輯測試（mock Qt，無需顯示器）
assets/gif/         7 個狀態 GIF（待機/得意/思考/拿筆待機/期待/連續繪製/間歇繪製）
assets/pics/        輸入計數達標時顯示的插圖
assets/favicon.ico  程式圖示
config/             AI 範本、座標與執行時個人設定 JSON
docs/               README、功能清單與打包說明
```

功能清單見 [功能清單.md](功能清單.md)，分享與打包注意事項見 [打包.txt](打包.txt)。

## 打包成 exe

```bash
pip install pyinstaller
pyinstaller --clean --noconfirm --onefile --windowed --name "Xiaoleimi-AI-Assistant2" --icon assets/favicon.ico --add-data "assets;assets" --add-data "config/AI配置.json.example;config" --distpath . --workpath build src/pet.py
```

請在專案根目錄執行打包命令，exe 會輸出在根目錄。發佈時另附 `config/座標配置.json` 與
`config/AI配置.json.example`，不要附含真實金鑰的 `config/AI配置.json`。

使用者首次啟動後會在 exe 同目錄的 `config/` 建立個人設定，再填入自己的 API key。

> 打包後**開機自啟**會寫入 exe 的真實路徑（PyInstaller 下用 `sys.argv[0]`，
> 而非 `sys.executable`——後者在 onefile 模式下指向臨時解壓目錄，會導致自啟失效）。

## 改造為其他角色

1. 把角色素材按同樣命名替換到 `assets/gif/`（`待機.gif` 必須存在，作為預設狀態）；
2. 準備待機、表情及想提供為雙擊動作的 GIF；
3. 修改 `GIF_NAMES` 適配新角色的動作。
