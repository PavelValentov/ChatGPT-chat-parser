"""Тесты модуля прокрутки."""

from unittest.mock import patch

from src.scanner import ScanState
from src.scroller import get_last_page_hashes, adaptive_scroll_down


class TestGetLastPageHashes:
    def test_returns_correct_last_n_hashes(self, sample_messages):
        """Возвращает хеши последних N сообщений."""
        state = ScanState(messages=sample_messages)
        hashes = get_last_page_hashes(state, count=2)
        expected = {hash(sample_messages[-1]), hash(sample_messages[-2])}
        assert hashes == expected

    def test_returns_all_if_less_than_count(self):
        """Если сообщений меньше N, возвращает все."""
        state = ScanState(messages=["одно сообщение тут"])
        hashes = get_last_page_hashes(state, count=3)
        assert len(hashes) == 1


class TestAdaptiveScrollDown:
    @patch("src.scroller.pyautogui")
    def test_scroll_amount_based_on_last_found_y(self, mock_pyautogui):
        """Скролл пропорционален расстоянию от start до last_found_y."""
        # last_found_y=500, scan_y_start=100, overlap=80 → distance=320 → units=64
        adaptive_scroll_down(400.0, 300.0, scan_y_start=100, last_found_y=500)
        # Должен быть scroll с отрицательными значениями
        scroll_calls = mock_pyautogui.scroll.call_args_list
        total_scrolled = sum(c[0][0] for c in scroll_calls)
        assert total_scrolled < 0  # скролл вниз

    @patch("src.scroller.pyautogui")
    def test_fallback_when_no_messages_found(self, mock_pyautogui):
        """Если last_found_y=0, делаем фиксированный мягкий скролл."""
        adaptive_scroll_down(400.0, 300.0, scan_y_start=100, last_found_y=0)
        scroll_calls = mock_pyautogui.scroll.call_args_list
        assert len(scroll_calls) == 2  # два scroll(-60)
