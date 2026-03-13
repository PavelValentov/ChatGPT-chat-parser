# Screen Reader Agent (Context)

## 1. Project Overview
**Location:** `AI_agents/Screen reader`
**Status:** Production-ready (v2)
**Concept:** Специализированный агент для анализа содержимого экрана и автоматизации UI-взаимодействий. Первый инструмент — **ChatGPT Extractor** для извлечения истории чатов из десктопного ChatGPT.app (macOS).

## 2. Directory Structure
- **`src/`**: 8 модулей экстрактора v2.
- **`tests/`**: 20 unit/mock тестов (pytest).
- **`specs/`**: Функциональные требования, тестовые данные, документация проблем/решений.
- **`run.sh`**: Скрипт запуска с проверкой зависимостей.
- **`requirements.txt`**: pyautogui, pyperclip, pytest, pytest-mock.

## 3. Architecture (v2)

```
config.py → extractor.py (оркестратор)
               ├── window.py    (Quartz/AppKit — окно, фокус, Escape)
               ├── clipboard.py (Cmd+A/C → pyperclip)
               ├── scanner.py   (поблочное сканирование + дедупликация)
               ├── scroller.py  (адаптивная прокрутка //9 + overlap 80px)
               ├── verifier.py  (верификация по тестовому файлу, --verify)
               └── formatter.py (Markdown export)
```

## 4. Key Technical Decisions
- **Quartz CGWindowListCopyWindowInfo** для bounds окна — НЕ требует Accessibility
- **AppKit NSWorkspace** для проверки фокуса — мгновенно, без subprocess
- **Quartz CGEventSourceKeyState** для Escape — опрос каждую итерацию
- **Раздельные координаты**: `scroll_x` (центр окна) vs `center_x` (смещение -200px для кликов)
- **Адаптивный скролл**: `scroll_units = max(1, (last_found_y - scan_y_start - 80) // 9)`
- **Детекция конца**: 2 страницы подряд без новых сообщений (сравнение len(messages) до/после)
- **pyautogui.PAUSE=0.01**, `MINIMUM_DURATION=0` для скорости
- **Верификация** только в dev-режиме (`--verify`)

## 5. Running

```bash
# Быстрый запуск
./run.sh

# Вручную
python3 -m src.extractor

# С верификацией (для разработки)
python3 -m src.extractor --verify

# Тесты
python -m pytest tests/ -v
```

## 6. Dependencies
```
pyautogui>=0.9.54, pyperclip>=1.8.2, pytest>=8.0, pytest-mock>=3.12
```
macOS native: Quartz, AppKit (предустановлены с Python from brew/pyenv).

## 7. Output
`output/ChatGPT_StepTested_HHMMSS.md` — Markdown с `---` разделителями.

## 8. Known Limitations
- Картинки в чате могут открыть модальное окно при клике (обходится Escape)
- Формулы LaTeX копируются как raw-текст
- Работает только с macOS + ChatGPT.app
