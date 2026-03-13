"""Главный оркестратор извлечения чата из ChatGPT."""

import time

import pyautogui

from src.config import (
    APP_NAME,
    CENTER_X_OFFSET,
    MAX_PAGES,
    RIGHT_X_OFFSET,
    RIGHT_X_RATIO,
    SCAN_Y_END_RATIO,
    SCAN_Y_START_RATIO,
    TEST_FILE,
)
from src.formatter import save_chat
from src.scanner import ScanState, is_chat_end, scan_page
from src.scroller import adaptive_scroll_down, scroll_to_top
from src.verifier import load_expected_messages
from src.window import AppNotActiveError, UserAbortError, activate_app, get_window_bounds, is_escape_pressed


def extract_full_chat(verify: bool = False) -> list[str] | None:
    """Извлекает полный чат из окна ChatGPT. Обёртка для обратной совместимости."""
    msgs, _ = _extract_with_state(verify=verify)
    return msgs


def _print_summary(state: ScanState, expected_msgs: list[str], start_time: float):
    """Печатает итоги верификации."""
    elapsed = time.time() - start_time
    print(f"\n{'='*50}")
    print(f"Собрано: {len(state.messages)} блоков за {elapsed:.1f}с")
    if expected_msgs:
        verified = state.expected_idx
        total = len(expected_msgs)
        print(f"Верифицировано: {verified}/{total}")
        if state.skipped_count > 0:
            print(f"ПРОПУЩЕНО сообщений: {state.skipped_count}")
        if verified < total:
            print(f"Не найдено последних: {total - verified}")
    print(f"{'='*50}")


_current_state: ScanState | None = None
"""Глобальная ссылка на текущее состояние для сохранения при прерывании."""


def _extract_with_state(verify: bool = False) -> tuple[list[str] | None, ScanState | None]:
    """Обёртка, сохраняющая state для доступа при прерывании."""
    global _current_state
    expected_msgs: list[str] = []
    if verify:
        expected_msgs = load_expected_messages(TEST_FILE)
        if expected_msgs:
            print(f"Загружено {len(expected_msgs)} ожидаемых сообщений для верификации.")
    state = ScanState()
    _current_state = state

    activate_app(APP_NAME)

    bounds = get_window_bounds(APP_NAME)
    if not bounds:
        print("Не удалось получить границы окна.")
        return None, None
    x, y, w, h = bounds

    scroll_x = x + (w * 0.5)               # центр окна для скролла
    center_x = scroll_x + CENTER_X_OFFSET   # левее — для клика по AI-ответам
    right_x = x + (w * RIGHT_X_RATIO) + RIGHT_X_OFFSET
    center_y = y + h * 0.5

    scroll_to_top(scroll_x, center_y)

    scan_y_start = int(y + (h * SCAN_Y_START_RATIO))
    scan_y_end = int(y + (h * SCAN_Y_END_RATIO))

    start_time = time.time()

    for page in range(MAX_PAGES):
        print(f"\n--- Страница {page + 1} ---")

        state, found_last = scan_page(
            state, scan_y_start, scan_y_end,
            center_x, right_x, expected_msgs, start_time,
        )

        if found_last:
            _print_summary(state, expected_msgs, start_time)
            return state.messages, state

        if is_chat_end(state):
            print("2 страницы без новых сообщений — конец чата.")
            _print_summary(state, expected_msgs, start_time)
            return state.messages, state

        adaptive_scroll_down(scroll_x, center_y, scan_y_start, state.last_found_y)

    _print_summary(state, expected_msgs, start_time)
    return state.messages, state


if __name__ == "__main__":
    import sys

    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.01          # было 0.1 — убираем 100мс на каждый вызов
    pyautogui.MINIMUM_DURATION = 0   # мгновенное перемещение мыши

    verify_mode = "--verify" in sys.argv
    all_msgs = None
    reason = ""
    try:
        all_msgs, _ = _extract_with_state(verify=verify_mode)
    except AppNotActiveError as e:
        reason = f"Приложение потеряло фокус: {e}"
    except UserAbortError:
        reason = "Нажат Escape — прерывание."
    except (KeyboardInterrupt, pyautogui.FailSafeException):
        reason = "Прервано пользователем (Ctrl+C / FailSafe)"

    if reason:
        print(f"\n[СТОП] {reason}")
        if _current_state and _current_state.messages:
            all_msgs = _current_state.messages
            print(f"Сохраняю {len(all_msgs)} собранных блоков...")

    if all_msgs:
        path = save_chat(all_msgs)
        print(f"Файл: {path}")
    else:
        print("Нечего сохранять.")
