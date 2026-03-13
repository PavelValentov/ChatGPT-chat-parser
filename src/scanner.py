"""Основная логика сканирования страницы."""

import time
from dataclasses import dataclass, field

import pyautogui

from src.clipboard import copy_block
from src.config import (
    APP_NAME,
    EMPTY_STEP,
    FIRST_MSG_STEP,
    JUMP_BASE,
    JUMP_DIVISOR,
    LAST_MARKER,
    MAX_JUMP,
    TIME_GUARD,
)
from src.verifier import verify_message
from src.window import check_safe_to_click, is_escape_pressed, UserAbortError


@dataclass
class ScanState:
    """Состояние сканирования чата."""
    messages: list[str] = field(default_factory=list)
    seen_hashes: set[int] = field(default_factory=set)
    expected_idx: int = 0
    empty_pages_count: int = 0
    skipped_count: int = 0
    last_found_y: int = 0  # Y-координата последнего найденного сообщения
    prev_msg_count: int = 0  # кол-во сообщений на конец предыдущей страницы


def calculate_jump(content_len: int, is_first_on_page: bool) -> int:
    """Вычисляет размер прыжка после найденного сообщения."""
    if is_first_on_page:
        return FIRST_MSG_STEP
    return min(MAX_JUMP, JUMP_BASE + content_len // JUMP_DIVISOR)


def scan_page(
    state: ScanState,
    scan_y_start: int,
    scan_y_end: int,
    center_x: float,
    right_x: float,
    expected_msgs: list[str],
    start_time: float,
) -> tuple[ScanState, bool]:
    """Сканирует одну страницу. Возвращает (state, found_last)."""
    check_safe_to_click(APP_NAME)

    curr_y = scan_y_start
    page_messages_count = 0
    clicks_since_check = 0

    while curr_y < scan_y_end:
        found_new = False

        if is_escape_pressed():
            raise UserAbortError("Escape во время сканирования.")

        clicks_since_check += 1
        if clicks_since_check >= 15:
            check_safe_to_click(APP_NAME)
            clicks_since_check = 0

        for tx in [center_x, right_x]:
            pyautogui.click(tx, curr_y)
            content = copy_block()

            if content and hash(content) not in state.seen_hashes:
                state.messages.append(content)
                state.seen_hashes.add(hash(content))
                page_messages_count += 1
                found_new = True
                state.last_found_y = curr_y

                print(f"[{len(state.messages)}] {content[:50]}...")

                new_idx, matched = verify_message(
                    content, expected_msgs, state.expected_idx
                )
                if not matched:
                    state.skipped_count += (new_idx - state.expected_idx - 1)
                state.expected_idx = new_idx

                is_first = page_messages_count == 1
                jump = calculate_jump(len(content), is_first)
                curr_y += jump

                if LAST_MARKER in content and (time.time() - start_time > TIME_GUARD):
                    print("Конец чата найден!")
                    return state, True
                break

        if not found_new:
            curr_y += EMPTY_STEP

    current_count = len(state.messages)
    if current_count == state.prev_msg_count:
        # Скролл не дал новых сообщений — мы на дне
        state.empty_pages_count += 1
    else:
        state.empty_pages_count = 0
    state.prev_msg_count = current_count

    return state, False


def is_chat_end(state: ScanState) -> bool:
    """Проверяет, достигнут ли конец чата (2 страницы подряд без новых сообщений)."""
    return state.empty_pages_count >= 2
