# -*- coding: utf-8 -*-
"""設定面板：集中管理配色（對話框／計數器／動作底色）與原右鍵選單各項設定"""

import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from constants import GIF_NAMES

# [AI-NOTE][功能區塊] 主題配色預設色票（BUBBLE_PRESETS）：定義設定面板下拉選單之（底色、邊框色、文字色）組合
# 預設配色方案（名稱: (底色, 邊框色, 文字色)）
BUBBLE_PRESETS = {
    "純白（預設）": ("#ffffff", "#cccccc", "#000000"),
    "溫柔米白": ("#fffaf0", "#e6d8b5", "#333333"),
    "柔和淺藍": ("#e8f4fd", "#90caf9", "#000000"),
    "淡雅嫩綠": ("#eef8f0", "#a5d6a7", "#000000"),
    "原版粉紅": ("#ffb6d5", "#ff8fbf", "#000000"),
    "深色模式": ("#2b2b2b", "#555555", "#ffffff"),
}


# [AI-NOTE][功能區塊] 桌寵設定面板（SettingsWindow）：整合主題配色（含自選色與預覽）、雙擊動作、稱呼、開機自啟、輸入計數與剪貼簿轉譯設定
class SettingsWindow(QWidget):
    """桌寵設定視窗"""

    def __init__(self, pet, parent=None):
        super().__init__(parent)
        self._pet = pet
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowTitle("⚙️ 照顧員設定")
        self.setFixedSize(360, 440)
        self.setStyleSheet("font-size: 13px; background: #fafafa; color: #222222;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        # 1) 對話框／計數器／思考與驚訝底色
        layout.addWidget(QLabel("主題底色（對話框、計數器、思考/驚訝符號）"))
        color_row = QHBoxLayout()
        self._preset_cb = QComboBox(self)
        self._preset_cb.addItems(list(BUBBLE_PRESETS.keys()) + ["自訂配色"])
        self._preset_cb.currentTextChanged.connect(self._apply_preset)
        pick_btn = QPushButton("自選底色…", self)
        pick_btn.clicked.connect(self._pick_custom_bg)
        color_row.addWidget(self._preset_cb, 1)
        color_row.addWidget(pick_btn)
        layout.addLayout(color_row)

        self._preview_label = QLabel("預覽：喝杯茶吧，不要太累喔～", self)
        self._preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._preview_label)

        # 2) 左鍵雙擊動作
        layout.addWidget(QLabel("🖱 左鍵雙擊動作"))
        self._dbl_cb = QComboBox(self)
        self._dbl_cb.addItems([name.replace(".gif", "") for name in GIF_NAMES])
        self._dbl_cb.currentIndexChanged.connect(self._pet.set_double_click_action)
        layout.addWidget(self._dbl_cb)

        # 3) 稱呼設定
        layout.addWidget(QLabel("✏️ 稱呼設定"))
        self._gender_cb = QComboBox(self)
        self._gender_cb.addItems(["未設定（主人）", "男（你）", "女（妳）"])
        self._gender_cb.currentIndexChanged.connect(self._on_gender_changed)
        layout.addWidget(self._gender_cb)

        # 4) 功能開關
        self._autostart_cb = QCheckBox("開機自啟（僅 Windows）", self)
        self._autostart_cb.setEnabled(sys.platform.startswith("win"))
        self._autostart_cb.toggled.connect(self._on_autostart_toggled)
        layout.addWidget(self._autostart_cb)

        self._input_cb = QCheckBox("輸入計數與插圖（滿 50 次觸發，只計次）", self)
        self._input_cb.toggled.connect(self._pet.toggle_input_monitoring)
        layout.addWidget(self._input_cb)

        self._hex_cb = QCheckBox("📋 剪貼簿網址／十六進制亂碼轉譯", self)
        self._hex_cb.toggled.connect(self._pet.toggle_clipboard_hex)
        layout.addWidget(self._hex_cb)

        # 5) 動作按鈕
        reset_btn = QPushButton("重置桌寵位置與大小", self)
        reset_btn.clicked.connect(self._pet.reset_position_and_size)
        layout.addWidget(reset_btn)

        layout.addStretch(1)
        self.sync_from_pet()

    def _refresh_preview(self):
        bg = self._pet.bubble_bg_color
        border = self._pet.bubble_border_color
        text = self._pet.bubble_text_color
        self._preview_label.setStyleSheet(
            f"background: {bg}; color: {text};"
            f"border: 1px solid {border}; border-radius: 10px; padding: 6px;"
        )

    # [AI-NOTE][功能區塊] 狀態雙向同步與事件處理：開啟時同步 DesktopPet 狀態（防訊號誤觸），並處理色票、自選色、稱呼與開機自啟切換
    def sync_from_pet(self):
        """從 pet 同步目前狀態到介面（blockSignals 防止初始化時誤觸回呼）"""
        widgets = (
            self._preset_cb,
            self._dbl_cb,
            self._gender_cb,
            self._autostart_cb,
            self._input_cb,
            self._hex_cb,
        )
        for w in widgets:
            w.blockSignals(True)

        current_tuple = (
            self._pet.bubble_bg_color.lower(),
            self._pet.bubble_border_color.lower(),
            self._pet.bubble_text_color.lower(),
        )
        matched = "自訂配色"
        for name, (bg, bd, tx) in BUBBLE_PRESETS.items():
            if (bg.lower(), bd.lower(), tx.lower()) == current_tuple:
                matched = name
                break
        self._preset_cb.setCurrentText(matched)
        self._refresh_preview()

        dbl_idx = self._pet.double_click_index
        if not (0 <= dbl_idx < len(GIF_NAMES)):
            dbl_idx = 0
        self._dbl_cb.setCurrentIndex(dbl_idx)
        self._gender_cb.setCurrentIndex(
            {None: 0, "男": 1, "女": 2}.get(self._pet.gender, 0)
        )
        self._autostart_cb.setChecked(self._pet._autostart)
        self._input_cb.setChecked(self._pet._input_monitor_enabled)
        self._hex_cb.setChecked(self._pet.clipboard_hex_enabled)

        for w in widgets:
            w.blockSignals(False)

    def _apply_preset(self, name):
        if name not in BUBBLE_PRESETS:
            return
        bg, border, text = BUBBLE_PRESETS[name]
        self._pet.set_bubble_colors(bg, border, text)
        self._refresh_preview()

    def _pick_custom_bg(self):
        color = QColorDialog.getColor(
            QColor(self._pet.bubble_bg_color), self, "選擇主題底色"
        )
        if not color.isValid():
            return
        text_color = "#ffffff" if color.lightness() < 128 else "#000000"
        border_color = (
            color.lighter(135).name()
            if color.lightness() < 128
            else color.darker(120).name()
        )
        self._pet.set_bubble_colors(color.name(), border_color, text_color)
        self._preset_cb.blockSignals(True)
        self._preset_cb.setCurrentText("自訂配色")
        self._preset_cb.blockSignals(False)
        self._refresh_preview()

    def _on_gender_changed(self, idx):
        self._pet.set_gender([None, "男", "女"][idx])

    def _on_autostart_toggled(self, checked):
        if not self._pet._set_autostart(checked):
            self._autostart_cb.blockSignals(True)
            self._autostart_cb.setChecked(self._pet._autostart)
            self._autostart_cb.blockSignals(False)

    def closeEvent(self, event):
        self._pet.settings_window = None
        event.accept()
