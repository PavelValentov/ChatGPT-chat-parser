"""Константы и настройки экстрактора ChatGPT."""

import os
from pathlib import Path

# Корневая директория проекта (родитель src/)
BASE_DIR = Path(__file__).resolve().parent.parent

# Пути
DEST_FOLDER = Path(os.environ.get("SCREEN_READER_OUTPUT", str(BASE_DIR / "output")))
APP_NAME = "ChatGPT"
TEST_FILE = BASE_DIR / "specs" / "Test_File.md"

# Маркер конца чата
LAST_MARKER = os.environ.get("SCREEN_READER_LAST_MARKER", "")

# Параметры прокрутки вверх
SCROLL_UP_INTENSITY = 350
SCROLL_UP_ITERATIONS = 100

# Параметры прокрутки вниз
SCROLL_DOWN_STEPS = [-60, -60]

# Параметры области сканирования (доля от высоты окна)
SCAN_Y_START_RATIO = 0.01
SCAN_Y_END_RATIO = 0.88

# Смещения кликов
CENTER_X_OFFSET = -200
RIGHT_X_RATIO = 0.82
RIGHT_X_OFFSET = 0

# Параметры прыжков при сканировании
MAX_JUMP = 180
JUMP_BASE = 30
JUMP_DIVISOR = 15
FIRST_MSG_STEP = 25
EMPTY_STEP = 15

# Тайминги (секунды)
CLIPBOARD_SLEEP = 0.03
ACTIVATE_SLEEP = 0.8

# Лимиты
MAX_PAGES = 80
MAX_EMPTY_PAGES = 2
TIME_GUARD = 15
