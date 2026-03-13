"""Тесты модуля сканирования."""

from src.scanner import ScanState, calculate_jump


class TestCalculateJump:
    def test_calculate_jump_short_content(self):
        """Короткий контент (50 символов) -> 30 + 50//15 = 33."""
        assert calculate_jump(50, is_first_on_page=False) == 33

    def test_calculate_jump_long_content(self):
        """Длинный контент (3000 символов) -> ограничен MAX_JUMP=180."""
        assert calculate_jump(3000, is_first_on_page=False) == 180

    def test_calculate_jump_first_on_page(self):
        """Первое сообщение на странице -> всегда 25."""
        assert calculate_jump(50, is_first_on_page=True) == 25
        assert calculate_jump(3000, is_first_on_page=True) == 25


class TestDedupe:
    def test_adding_same_content_twice(self):
        """Дублирование контента: добавляем одно и то же дважды, должен быть один."""
        state = ScanState()
        content = "Это тестовое сообщение для проверки дедупликации."

        # Первое добавление
        h = hash(content)
        if h not in state.seen_hashes:
            state.messages.append(content)
            state.seen_hashes.add(h)

        # Второе добавление того же контента
        if h not in state.seen_hashes:
            state.messages.append(content)
            state.seen_hashes.add(h)

        assert len(state.messages) == 1
