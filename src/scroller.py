"""Логика прокрутки с обнаружением перекрытия."""

import time

import pyautogui

from src.clipboard import copy_block
from src.config import SCROLL_UP_INTENSITY, SCROLL_UP_ITERATIONS
from src.scanner import ScanState
from src.window import is_escape_pressed, UserAbortError


def scroll_to_top(center_x: float, center_y: float) -> None:
    """Прокручивает окно вверх до упора с ранним завершением."""
    print("Прокрутка вверх...")
    pyautogui.click(center_x, center_y)
    last_content = ""

    for i in range(SCROLL_UP_ITERATIONS):
        if is_escape_pressed():
            raise UserAbortError("Escape во время прокрутки вверх.")
        pyautogui.scroll(SCROLL_UP_INTENSITY)

        if (i + 1) % 20 == 0:
            pyautogui.click(center_x, center_y)
            content = copy_block() or ""
            if content == last_content and content:
                print(f"  Верх достигнут на итерации {i + 1}.")
                break
            last_content = content

    time.sleep(0.15)


def adaptive_scroll_down(
    center_x: float,
    center_y: float,
    scan_y_start: int,
    last_found_y: int,
) -> None:
    """Адаптивная прокрутка: скроллит так, чтобы последнее сообщение
    оказалось в верхней трети экрана. Это гарантирует overlap.

    Расстояние скролла = last_found_y - scan_y_start - overlap_margin
    """
    if last_found_y <= scan_y_start:
        # Не нашли сообщений — фиксированный мягкий скролл
        pyautogui.moveTo(center_x, center_y)
        pyautogui.scroll(-60)
        pyautogui.scroll(-60)
        time.sleep(0.15)
        return

    # Считаем сколько пикселей нужно прокрутить
    # Хотим: последнее сообщение со страницы N оказалось в верхней части страницы N+1
    overlap_margin = 80  # пикселей overlap сверху
    scroll_distance = last_found_y - scan_y_start - overlap_margin

    if scroll_distance < 30:
        scroll_distance = 30  # минимальный скролл

    # Конвертируем пиксели в scroll-юниты
    # На macOS с ChatGPT.app: 1 scroll unit ≈ 10-15px
    # Консервативная оценка чтобы не проскочить
    scroll_units = max(1, scroll_distance // 9)

    pyautogui.moveTo(center_x, center_y)
    # Делаем скролл порциями по 20 юнитов
    remaining = scroll_units
    while remaining > 0:
        chunk = min(remaining, 20)
        pyautogui.scroll(-chunk)
        remaining -= chunk

    time.sleep(0.15)


def get_last_page_hashes(state: ScanState, count: int = 3) -> set[int]:
    """Возвращает хеши последних N сообщений из состояния."""
    recent = state.messages[-count:] if len(state.messages) >= count else state.messages
    return {hash(msg) for msg in recent}
