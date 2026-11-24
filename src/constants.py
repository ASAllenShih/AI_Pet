# -*- coding: utf-8 -*-
"""常量配置：GIF 列表、互動選項與 AI 配置模板等"""

# 桌寵使用的 GIF 順序，索引與 assets/gif/ 目錄對應
# [AI-NOTE][功能區塊] 桌寵動畫與單擊互動常數：定義 7 個 GIF 狀態順序與單擊隨機表情索引（1=得意、2=思考、4=期待）
GIF_NAMES = ['待機.gif', '得意.gif', '思考.gif', '拿筆待機.gif', '期待.gif', '連續繪製.gif', '間歇繪製.gif']

# 單擊互動時可能切換的表情（得意/思考/期待）
CLICK_REACTION_OPTIONS = [1, 2, 4]

# ============ 使用者性別與稱謂 ============
# 首次啟動需選擇性別，稱謂隨性別變化（未設定時預設叫"共犯"）
# [AI-NOTE][功能區塊] 使用者性別與稱謂設定：定義稱謂儲存檔名與男女對應稱呼對照表
GENDER_FILE = '使用者.json'
GENDER_ADDRESS = {'男': '我的共犯先生', '女': '我的共犯小姐'}

# ============ AI 聊天配置 ============
# [AI-NOTE][功能區塊] Gemini AI 預設設定範本：定義設定檔名、Gemini v1beta 端點、文字／視覺模型、角色提示詞與歷史上限
AI_CONFIG_FILE = 'AI配置.json'
AI_CONFIG_TEMPLATE = {
    'base_url': 'https://generativelanguage.googleapis.com/v1beta',
    'api_key': '',
    'model': 'gemini-3.5-flash',
    'vision_model': 'gemini-3.5-flash',
    'system_prompt': ('你是小蕾米，住在 Windows 桌面上的小桌寵，是共犯最靠譜的搭檔。'
                      '說話調皮搞怪、愛接梗、偶爾吐槽，中二但嘴硬心軟，'
                      '陰陽怪氣裡藏著對對方的關心。'
                      '回答儘量簡短活潑，不超過 100 字，偶爾帶點可愛的語氣詞，'
                      '使用者以繁體中文提問時，請以繁體中文回答；使用者以英文提問時，請以英文回答。'),
    'max_history': 10,
}
