"""Операции с буфером обмена для захвата текста."""

import time
import pyautogui
import pyperclip
from src.config import CLIPBOARD_SLEEP


def copy_block(sleep_time: float = CLIPBOARD_SLEEP) -> str | None:
    """Выделяет всё и копирует в буфер."""
    pyperclip.copy("___EMPTY___")
    pyautogui.hotkey('command', 'a')
    pyautogui.hotkey('command', 'c')
    time.sleep(sleep_time)
    raw = pyperclip.paste()
    content = raw.strip() if raw else ""
    if is_valid_content(content):
        return content
    # Retry один раз с чуть большей задержкой
    time.sleep(0.02)
    raw = pyperclip.paste()
    content = raw.strip() if raw else ""
    return content if is_valid_content(content) else None


def is_valid_content(content: str) -> bool:
    """Проверяет, что контент валиден для сохранения."""
    if not content:
        return False
    if len(content) <= 10:
        return False
    if content == "___EMPTY___":
        return False
    if "osascript" in content:
        return False
    return True
