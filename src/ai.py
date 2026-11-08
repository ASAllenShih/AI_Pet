# -*- coding: utf-8 -*-
"""AI 聊天邏輯：後臺請求執行緒 + 訊息歷史裁剪"""
import datetime
import base64
import json
import os
import re
import traceback
import urllib.error
import urllib.parse
import urllib.request
from PyQt6.QtCore import QThread, pyqtSignal

REQUEST_TIMEOUT_SECONDS = 60


def trim_history(history, max_history):
    """保留首條 system 訊息 + 最近 max_history 條對話訊息"""
    if not history:
        return history
    return [history[0]] + history[1:][-max_history:]


class AIWorker(QThread):
    """後臺執行緒呼叫 Gemini generateContent API，避免阻塞介面"""
    finished = pyqtSignal(str, str)

    def __init__(self, base_url, api_key, model, messages, parent=None, log_path=None):
        super().__init__(parent)
        self._base_url = base_url.rstrip('/')
        self._api_key = api_key
        self._model = model
        self._messages = messages
        self._log_path = log_path or os.path.join(
            os.path.dirname(os.path.abspath(__file__)), 'ERROR.TXT')

    def run(self):
        try:
            url = '{}/models/{}:generateContent?key={}'.format(
                self._base_url, urllib.parse.quote(self._model, safe=''),
                urllib.parse.quote(self._api_key, safe=''))
            self._url = url
            payload = self._build_payload(self._messages)
            req = urllib.request.Request(
                url, data=json.dumps(payload).encode('utf-8'), method='POST')
            req.add_header('Content-Type', 'application/json')
            with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_SECONDS) as resp:
                data = json.loads(resp.read().decode('utf-8'))
            content = ''.join(
                part.get('text', '')
                for part in data['candidates'][0]['content']['parts'])
            if not content:
                raise ValueError('Gemini 回應中沒有文字內容：{}'.format(
                    json.dumps(data, ensure_ascii=False)[:1000]))
            self.finished.emit(content, '')
        except Exception as e:
            self._write_error_log(e)
            self.finished.emit('', '{}'.format(e))

    @staticmethod
    def _build_payload(messages):
        """將聊天訊息與 OpenAI 格式圖片轉為 Gemini 原生內容格式"""
        system_parts = []
        contents = []
        for message in messages:
            role = message.get('role', 'user')
            content = message.get('content', '')
            if role == 'system':
                if content:
                    system_parts.append(str(content))
                continue

            parts = []
            if isinstance(content, str):
                if content:
                    parts.append({'text': content})
            elif isinstance(content, list):
                for item in content:
                    if item.get('type') == 'text':
                        parts.append({'text': item.get('text', '')})
                    elif item.get('type') == 'image_url':
                        image_url = item.get('image_url', {}).get('url', '')
                        header, separator, image_data = image_url.partition(',')
                        if not separator or not header.startswith('data:') or ';base64' not in header:
                            raise ValueError('Gemini 圖片需使用 base64 data URL')
                        mime_type = header[5:].split(';', 1)[0]
                        parts.append({'inlineData': {
                            'mimeType': mime_type,
                            'data': image_data,
                        }})

            if parts:
                contents.append({
                    'role': 'model' if role == 'assistant' else 'user',
                    'parts': parts,
                })

        payload = {'contents': contents}
        if system_parts:
            payload['systemInstruction'] = {'parts': [{'text': '\n'.join(system_parts)}]}
        return payload

    def _write_error_log(self, error):
        """追加 AI 請求錯誤診斷，不記錄對話內容或 API 金鑰"""
        parsed_url = urllib.parse.urlsplit(getattr(self, '_url', self._base_url))
        safe_netloc = parsed_url.netloc.rsplit('@', 1)[-1]
        endpoint = urllib.parse.urlunsplit(
            (parsed_url.scheme, safe_netloc, parsed_url.path, '', ''))

        def redact(text):
            if self._api_key:
                text = text.replace(self._api_key, '[REDACTED]')
            return re.sub(r'(https?://[^\s?]+)\?[^\s]+', r'\1?[REDACTED]', text)

        error_details = redact(''.join(traceback.format_exception(
            type(error), error, error.__traceback__)))
        record = [
            '',
            '[{}]'.format(datetime.datetime.now().astimezone().isoformat(timespec='seconds')),
            'Endpoint: {}'.format(endpoint),
            'Model: {}'.format(self._model),
            'Timeout: {} seconds'.format(REQUEST_TIMEOUT_SECONDS),
        ]
        if isinstance(error, urllib.error.HTTPError):
            record.append('HTTP status: {} {}'.format(error.code, error.reason))
            try:
                response_body = error.read(4096).decode('utf-8', errors='replace')
            except Exception:
                response_body = ''
            if response_body:
                record.extend(['HTTP response body (first 4096 bytes):', redact(response_body)])
        record.extend(['Traceback:', error_details, '-' * 72])
        try:
            with open(self._log_path, 'a', encoding='utf-8') as log_file:
                log_file.write('\n'.join(record) + '\n')
        except OSError:
            pass
