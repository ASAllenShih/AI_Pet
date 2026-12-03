# -*- coding: utf-8 -*-
"""AI 聊天：短氣泡 + 完整聊天視窗"""

import base64
import os
import time

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QFileDialog,
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ai import AIWorker, trim_history


# [AI-NOTE][功能區塊] 桌寵回覆短氣泡（SpeechBubble）：於桌寵上方顯示短訊，含淡入上浮→停留 6 秒→淡出動畫，左鍵點擊可開啟聊天視窗
class SpeechBubble(QWidget):
    """AI 回覆短氣泡：在桌寵上方短暫顯示，點選可開啟聊天視窗"""

    def __init__(
        self,
        text,
        start_pos,
        on_click=None,
        bg_color="#ffffff",
        border_color="#cccccc",
        text_color="#000000",
        hold_ms=6000,
        parent=None,
    ):
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self._on_click = on_click

        label = QLabel(text, self)
        label.setWordWrap(True)
        label.setMaximumWidth(240)
        label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        label.setStyleSheet(
            f"background: {bg_color};"
            f"color: {text_color};"
            f"border: 1px solid {border_color}; border-radius: 10px; padding: 8px;"
        )
        label.adjustSize()
        margin = 12
        w = min(label.width() + margin * 2, 270)
        label.setFixedWidth(w - margin * 2)
        label.adjustSize()
        self.setFixedSize(w, label.height() + margin * 2)
        label.move(margin, margin)
        self._label = label

        self._base_x = start_pos.x()
        self._base_y = start_pos.y()
        self.move(start_pos)
        self._opacity_effect = QGraphicsOpacityEffect(self)
        self._opacity_effect.setOpacity(0.0)
        self.setGraphicsEffect(self._opacity_effect)
        self.show()

        self._anim_step = 0
        self._anim_start = 0.0
        self._hold_ms = hold_ms
        self._anim_timer = QTimer(self)
        self._anim_timer.timeout.connect(self._tick)
        self._anim_timer.start(30)

    def apply_colors(self, bg_color, border_color, text_color):
        """即時更新氣泡顏色（預留給階段 ④ 設定面板）"""
        self._label.setStyleSheet(
            f"background: {bg_color};"
            f"color: {text_color};"
            f"border: 1px solid {border_color}; border-radius: 10px; padding: 8px;"
        )

    def _tick(self):
        if self._anim_start == 0:
            self._anim_start = time.time()
        elapsed = (time.time() - self._anim_start) * 1000
        if self._anim_step == 0:
            t = min(elapsed / 250, 1)
            eased = 1 - (1 - t) ** 3
            self._opacity_effect.setOpacity(eased)
            self.move(self._base_x, self._base_y - int(10 * eased))
            if t >= 1:
                self._anim_step = 1
                self._anim_start = time.time()
        elif self._anim_step == 1:
            if elapsed >= self._hold_ms:
                self._anim_step = 2
                self._anim_start = time.time()
        elif self._anim_step == 2:
            t = min(elapsed / 400, 1)
            eased = t**3
            self._opacity_effect.setOpacity(1 - eased)
            if t >= 1:
                self._anim_timer.stop()
                self.close()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self._on_click:
                self._on_click()
            self.close()
        event.accept()


# [AI-NOTE][功能區塊] AI 聊天主視窗（AIChatWindow）：建立可捲動對話區、圖片附加、輸入框與傳送列
# [AI-NOTE][2.4 檢查] 殘留舊版描述：下方類別 docstring 仍寫「呼叫 OpenAI 相容介面」，實際已由 src/ai.py 改為 Gemini 原生 generateContent API
class AIChatWindow(QWidget):
    """AI 聊天視窗：訊息列表 + 輸入框（呼叫 Gemini 相容介面）"""

    def __init__(self, pet, config, parent=None):
        super().__init__(parent)
        self._pet = pet
        self._config = config
        self._history = [{"role": "system", "content": config.get("system_prompt", "")}]
        self._busy = False
        self._worker = None

        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowTitle("🍵 和照顧員聊天")
        self.setFixedSize(360, 480)
        self.setStyleSheet("font-size: 13px; background: #ffe4f1; color: black;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        self._scroll = QScrollArea(self)
        self._scroll.setWidgetResizable(True)
        self._scroll.setStyleSheet(
            "QScrollArea { background: transparent; border: none; }"
        )
        self._messages_host = QWidget()
        self._messages_layout = QVBoxLayout(self._messages_host)
        self._messages_layout.setContentsMargins(4, 4, 4, 4)
        self._messages_layout.setSpacing(6)
        self._messages_layout.addStretch()
        self._scroll.setWidget(self._messages_host)
        layout.addWidget(self._scroll, 1)

        input_row = QWidget(self)
        input_layout = QHBoxLayout(input_row)
        input_layout.setContentsMargins(0, 0, 0, 0)
        input_layout.setSpacing(6)
        self._attach_btn = QPushButton("圖片", input_row)
        self._attach_btn.setStyleSheet("color: black;")
        self._attach_btn.clicked.connect(self.attach_image)
        input_layout.addWidget(self._attach_btn)
        self._input = QLineEdit(input_row)
        self._input.setPlaceholderText("輸入問題，回車傳送…")
        self._input.setStyleSheet("placeholder-text-color: black; color: black;")
        self._input.returnPressed.connect(self.send)
        input_layout.addWidget(self._input, 1)
        self._send_btn = QPushButton("傳送", input_row)
        self._send_btn.setStyleSheet("color: black;")
        self._send_btn.clicked.connect(self.send)
        input_layout.addWidget(self._send_btn)
        layout.addWidget(input_row)

        self._pending_image = None
        self._add_message(
            "assistant",
            "✨ 你好呀，慢慢來沒關係喔～有什麼想聊的或需要幫忙的，都可以告訴我。",
        )

    # [AI-NOTE][功能區塊] 圖片附加與多模態訊息建構：開啟檔案選取器推斷 MIME、將圖片轉 Base64 Data URL，並渲染對話氣泡
    def attach_image(self):
        """選擇一張題目圖片附加到下次傳送"""
        path, _ = QFileDialog.getOpenFileName(
            self, "選擇題目圖片", "", "圖片檔案 (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        if not path:
            return
        ext = os.path.splitext(path)[1].lstrip(".").lower()
        mime = {
            "png": "image/png",
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "bmp": "image/bmp",
            "gif": "image/gif",
        }.get(ext, "image/png")
        self._pending_image = (path, mime)
        self._input.setPlaceholderText("已附加圖片，可輸入問題後傳送")
        self._input.setFocus()

    def _build_image_content(self, image, text):
        """把圖片轉成 OpenAI 相容的 content 列表"""
        path, mime = image
        with open(path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        content = [
            {
                "type": "image_url",
                "image_url": {"url": "data:{};base64,{}".format(mime, b64)},
            }
        ]
        content.append(
            {"type": "text", "text": text or "請仔細解答這張圖片中的題目，並給出過程。"}
        )
        return content

    def _add_message(self, role, text):
        label = QLabel(text, self._messages_host)
        label.setWordWrap(True)
        label.setMaximumWidth(320)
        label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        if role == "user":
            label.setStyleSheet(
                "background: #ffc6de; color: black;border-radius: 10px; padding: 8px;"
            )
        else:
            label.setStyleSheet(
                "background: #fff0f6; color: black;border-radius: 10px; padding: 8px;"
            )
        self._messages_layout.insertWidget(self._messages_layout.count() - 1, label)
        self._scroll.ensureWidgetVisible(label)

    # [AI-NOTE][功能區塊] 訊息送出與背景回覆回呼：驗證金鑰與忙碌鎖、裁剪歷史、啟動 AIWorker 並切換桌寵思考狀態與彈出短氣泡
    def send(self):
        text = self._input.text().strip()
        if not text and not self._pending_image:
            return
        if self._busy:
            return
        if not self._config.get("api_key"):
            QMessageBox.warning(
                self,
                "未配置 API",
                "請先在程式目錄的 config/AI配置.json 中填寫 api_key 後重試。",
            )
            return
        model = self._config.get("model", "")
        if self._pending_image:
            image = self._pending_image
            self._pending_image = None
            self._input.setPlaceholderText("輸入問題，回車傳送…")
            self._add_message("user", ("[圖片] " + text) if text else "[圖片]")
            self._history.append(
                {"role": "user", "content": self._build_image_content(image, text)}
            )
            model = self._config.get("vision_model", "") or model
        else:
            self._add_message("user", text)
            self._history.append({"role": "user", "content": text})
        self._input.clear()
        self._history = trim_history(
            self._history, int(self._config.get("max_history", 10))
        )
        self._busy = True
        self._send_btn.setEnabled(False)
        self._input.setEnabled(False)
        self._worker = AIWorker(
            self._config.get("base_url", ""),
            self._config.get("api_key", ""),
            model,
            list(self._history),
            self,
            self._pet._error_log_path,
        )
        self._worker.finished.connect(self._on_reply)
        self._pet.set_thinking(True)
        self._worker.start()

    def _on_reply(self, text, error):
        self._busy = False
        self._send_btn.setEnabled(True)
        self._input.setEnabled(True)
        self._pet.set_thinking(False)
        if error:
            self._add_message(
                "assistant",
                "[出錯了] {}\n詳細錯誤已寫入：{}".format(
                    error, self._pet._error_log_path
                ),
            )
            self._pet.show_bubble("唔，剛才出錯了…")
            return
        self._history.append({"role": "assistant", "content": text})
        self._add_message("assistant", text)
        self._pet.show_bubble(text)

    def closeEvent(self, event):
        self._pet.chat_window = None
        event.accept()
