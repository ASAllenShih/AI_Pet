# 小蕾米桌寵（原始碼版 · PyQt6）

技術棧：Python 3.13 + PyQt6，可用 PyInstaller 打包釋出。

## 為什麼用 PyQt6 而不是 PyQt5？

原版用 PyQt5（Qt 5.15.2）。在較新的 Windows 11 系統上，Qt 5.15.2 會出現
**"無法初始化 Qt 平臺外掛"** 而無法啟動（本機已驗證：原版 exe 與 pip 的 PyQt5
都會崩潰，而 Qt 6.11 完全正常）。因此本原始碼版已遷移到 PyQt6，API 與 Qt5 幾乎一致。

## 執行

```bash
pip install -r requirements.txt
python pet.py
```

依賴：`PyQt6`（介面）、`pynput`（僅計算鍵盤與滑鼠按下次數，不記錄輸入內容）。

## 操作

| 操作 | 效果 |
| --- | --- |
| 左鍵拖拽 | 移動桌寵位置 |
| 左鍵單擊 | 隨機表情互動（得意/思考/期待），2 秒後恢復 |
| 左鍵雙擊 | 在待機狀態與選定的「雙擊動作」之間切換（可自選動作） |
| 滑鼠滾輪 | 縮放大小（0.5x ~ 2x） |
| 輸入計數 | 白底黑字顯示目前次數；鍵盤按下與滑鼠點擊累計 50 次後播放繪圖 GIF 並顯示一張插圖，只計次、不記錄輸入內容 |
| 右鍵選單 | 聊天 / 定時提醒 / 重置位置和大小 / 開機自啟 / 雙擊動作 / 輸入計數開關 / 更換稱呼 / 退出 |

### 右鍵選單

- **開機自啟**：勾選後 Windows 開機自動啟動（寫登錄檔 `HKCU\...\Run`）
- **雙擊動作**：自選雙擊時要播放的 GIF（待機/得意/思考/拿筆待機/期待/連續繪製/間歇繪製）
- **更換稱呼（性別）**：男「我的共犯先生」/ 女「我的共犯小姐」

## AI 聊天

程式使用 Gemini 原生 `generateContent` API。倉庫只提交 `AI配置.json.example`（不含金鑰），
首次執行若沒有 `AI配置.json` 會自動從該示例生成；文字與圖片問答預設使用 `gemini-3.5-flash`。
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

1. 到 Google AI Studio 取得 Gemini API 金鑰，複製 `AI配置.json.example` 為 `AI配置.json` 並填入 `api_key`；
2. 右鍵桌寵 → **和小蕾米聊天**，回車傳送問題；
3. 回覆時桌寵上方會彈出短氣泡，點選氣泡可開啟完整聊天視窗；
4. 點聊天視窗裡的 **圖片** 按鈕可上傳題目截圖，蕾米會呼叫 `vision_model` 看圖解題；
5. 全部走標準庫 `urllib`，無需額外安裝依賴，回答不會阻塞介面。

> 首次啟動會彈窗詢問你的性別，稱謂隨性別變化（男「兄弟」/女「姐妹」），
> 存於 `使用者.json`，可隨時在右鍵選單「更換稱呼（性別）」裡修改。

## 保護你的 API Key

`AI配置.json`、`使用者.json`、`設定.json`、`鬧鐘配置.json` 等個人資料已列入
`.gitignore`，**不要提交真實 key 到倉庫**。開源自用即可：本地保留真實
`AI配置.json`，倉庫裡只帶 `AI配置.json.example`。

## 目錄結構

```
pet.py              桌寵主視窗（DesktopPet），入口檔案
constants.py        常量配置（GIF 列表、性別稱謂、AI 模板）
ai.py               AI 後臺請求執行緒（AIWorker）+ 訊息歷史裁剪
chat.py             AI 聊天（短氣泡 SpeechBubble + 聊天視窗 AIChatWindow）
alarm.py            定時提醒（鬧鐘 + 倒計時）
test_logic.py       離線邏輯測試（mock Qt 跑通，無需顯示器）
gif/                7 個狀態 GIF（待機/得意/思考/拿筆待機/期待/連續繪製/間歇繪製）
favicon.ico         程式圖示
AI配置.json.example  AI 配置模板（無金鑰，首次執行會複製成 AI配置.json）
座標配置.json        每個 GIF 的繪製偏移（缺失時使用預設值 0）
設定.json           記憶上次位置/大小（退出時自動生成）
使用者.json         記憶你的性別（首次啟動選擇後生成）
docs/               專案文件
```

功能清單見 [docs/功能清單.md](docs/功能清單.md)，分享與打包注意事項見 [打包.txt](打包.txt)。

## 打包成 exe

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "小蕾米AI助理" --icon favicon.ico --add-data "gif;gif" --add-data "pics;pics" --add-data "favicon.ico;." --add-data "AI配置.json.example;." pet.py
```

輸出在 `dist/小蕾米AI助理.exe`。發佈時將 `座標配置.json` 放在 exe 同目錄；
使用者首次啟動後會在該目錄建立 `AI配置.json`，再填入自己的 API key。
不要把含真實 key 的 `AI配置.json` 一起發佈。

> 打包後**開機自啟**會寫入 exe 的真實路徑（PyInstaller 下用 `sys.argv[0]`，
> 而非 `sys.executable`——後者在 onefile 模式下指向臨時解壓目錄，會導致自啟失效）。

## 改造為其他角色

1. 把角色素材按同樣命名替換到 `gif/`（`待機.gif` 必須存在，作為預設狀態）；
2. 準備待機、表情及想提供為雙擊動作的 GIF；
3. 修改 `GIF_NAMES` 適配新角色的動作。
