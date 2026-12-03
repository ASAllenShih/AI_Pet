# -*- coding: utf-8 -*-
"""獨立功能模組：監聽剪貼簿，自動將網址 %XX 編碼或十六進制字串轉譯為原文"""

import re
from urllib.parse import unquote

from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtWidgets import QApplication

# ============ 1. 純邏輯層（不依賴 Qt，方便單獨寫單元測試） ============
# [AI-NOTE][功能區塊] 剪貼簿純邏輯解碼層：優先以 urllib.parse.unquote 解碼 URL %XX 編碼，再嘗試純十六進制／0x／\x UTF-8 轉譯並排除純數字誤判

_PCT_HEX_RE = re.compile(r"%[0-9a-fA-F]{2}")
_HEX_TOKEN_RE = re.compile(r"^(?:(?:0x|\\x)?[0-9a-fA-F]{2}[\s,:-]*)+$")


def decode_hex_text(raw: str) -> str | None:
    """若輸入含 URL %XX 編碼或為合法 UTF-8 十六進制字串則回傳解碼結果，否則回傳 None"""
    text = (raw or "").strip()
    if not text or len(text) > 4096:
        return None

    # 1) 優先處理網址／文字中的百分號編碼（如 https://.../wiki/%E5%8F%B0%E7%81%A3）
    if _PCT_HEX_RE.search(text):
        try:
            decoded = unquote(text, encoding="utf-8", errors="strict")
            if decoded and decoded != text:
                if all(ch.isprintable() or ch in "\r\n\t" for ch in decoded):
                    return decoded
        except UnicodeDecodeError:
            pass

    # 2) 再處理純十六進制 / 0x / \x / 空白冒號分隔（排除日期、電話等純數字）
    if text.isdigit():
        return None
    if not _HEX_TOKEN_RE.match(text):
        return None
    cleaned = re.sub(r"(?:0x|\\x|[\s,:-])+", "", text)
    if len(cleaned) < 4 or len(cleaned) % 2 != 0:
        return None
    try:
        decoded = bytes.fromhex(cleaned).decode("utf-8")
    except (ValueError, UnicodeDecodeError):
        return None
    if not decoded.strip() or decoded == text:
        return None
    if not all(ch.isprintable() or ch in "\r\n\t" for ch in decoded):
        return None
    return decoded


# ============ 2. Qt 監聽元件（以 Signal 解耦主視窗） ============


# [AI-NOTE][功能區塊] 剪貼簿監聽元件（ClipboardHexWatcher）：透過 QApplication.clipboard().dataChanged 發出轉譯訊號，寫回時防自我觸發
class ClipboardHexWatcher(QObject):
    """監聽系統剪貼簿變動，轉譯成功時發出 decoded_ready(原文, 譯文)"""

    decoded_ready = pyqtSignal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._enabled = False
        self._last_text = ""

    def _get_clipboard(self):
        return QApplication.clipboard() if hasattr(QApplication, "clipboard") else None

    def start(self):
        if self._enabled:
            return
        cb = self._get_clipboard()
        if cb is None:
            return
        self._last_text = cb.text() or ""
        cb.dataChanged.connect(self._on_clipboard_changed)
        self._enabled = True

    def stop(self):
        if not self._enabled:
            return
        cb = self._get_clipboard()
        if cb is not None:
            try:
                cb.dataChanged.disconnect(self._on_clipboard_changed)
            except (TypeError, RuntimeError):
                pass
        self._enabled = False

    def write_text(self, text: str):
        """將轉譯結果寫回剪貼簿（先記錄 _last_text 避免觸發自己）"""
        cb = self._get_clipboard()
        if cb is None:
            return
        self._last_text = text
        cb.setText(text)

    def _on_clipboard_changed(self):
        cb = self._get_clipboard()
        if cb is None:
            return
        raw = cb.text() or ""
        if not raw or raw == self._last_text:
            return
        self._last_text = raw
        decoded = decode_hex_text(raw)
        if decoded is not None:
            self.decoded_ready.emit(raw, decoded)
