# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

**ChatGPT Screen Reader** — macOS-утилита для извлечения истории чатов из десктопного ChatGPT.app методом поблочного сканирования экрана. Работает через Quartz/AppKit API, **без Accessibility permissions**.

## Commands

```bash
# Запуск
python3 -m src.extractor

# Запуск с верификацией (dev-режим, сравнивает с specs/Test_File.md)
python3 -m src.extractor --verify

# Тесты (20 тестов)
python -m pytest tests/ -v

# Один тест
python -m pytest tests/test_scanner.py -v

# Установка зависимостей
pip install -r requirements.txt
```

## Architecture

Модульный пайплайн, оркестрируемый `extractor.py`:

```
extractor.py (точка входа, цикл по страницам)
  ├── window.py     — Quartz CGWindowListCopyWindowInfo (bounds окна),
  │                   AppKit NSWorkspace (фокус), CGEventSourceKeyState (Escape)
  ├── clipboard.py  — pyautogui Cmd+A/C → pyperclip.paste()
  ├── scanner.py    — ScanState dataclass, scan_page(), дедупликация по hash()
  ├── scroller.py   — scroll_to_top(), adaptive_scroll_down() с overlap 80px, divisor //9
  ├── verifier.py   — верификация по тестовому файлу (только --verify режим)
  └── formatter.py  — сохранение в Markdown (output/)
config.py — все константы: координаты кликов, тайминги, лимиты
```

**Поток данных:** находит окно → прокрутка в начало → цикл {scan_page → adaptive_scroll_down} → детекция конца (2 пустых страницы) → save_chat.

## Key Design Decisions

- **Quartz вместо System Events** — `CGWindowListCopyWindowInfo` не требует Accessibility permissions
- **AppKit NSWorkspace** для фокуса — мгновенно, без subprocess
- **Два клика на строку:** `center - 200px` (AI-ответы) и `82% ширины` (сообщения пользователя)
- **Дедупликация:** `hash(content)` в `seen_hashes` set
- **Адаптивный прыжок после сообщения:** `min(180, 30 + len//15)`, первое на странице — всегда 25px
- **pyperclip.paste()** может вернуть `None` (если в буфере картинка)
- **pyautogui.PAUSE=0.01**, `MINIMUM_DURATION=0` — минимальные задержки для скорости

## Testing

Тесты используют `pytest-mock` для мокирования macOS API (Quartz, AppKit, pyautogui). Фикстуры в `tests/conftest.py`. Тесты НЕ требуют запущенного ChatGPT.app.

## Platform

macOS only. Зависимости на системном уровне: `Quartz`, `AppKit` (предустановлены с Python из brew/pyenv).
