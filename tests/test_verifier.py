"""Тесты модуля верификации."""

from pathlib import Path

from src.verifier import clean_for_comparison, load_expected_messages, verify_message


class TestVerifyMessage:
    def test_verify_match(self):
        """Совпадающее сообщение продвигает индекс."""
        expected = ["Привет! Как дела? Расскажи мне что-нибудь интересное про мир."]
        idx, matched = verify_message(
            "Привет! Как дела? Расскажи мне что-нибудь интересное про мир.",
            expected, 0,
        )
        assert idx == 1
        assert matched is True

    def test_verify_no_match(self):
        """Несовпадающее сообщение → EXTRA, индекс не меняется."""
        expected = ["Привет! Как дела? Расскажи мне что-нибудь интересное про мир."]
        idx, matched = verify_message("Совсем другой текст для проверки.", expected, 0)
        assert idx == 0
        assert matched is True  # EXTRA — не ошибка, просто не из файла

    def test_verify_skip_detection(self):
        """Пропуск сообщений обнаруживается через lookahead."""
        expected = [
            "Первое сообщение для тестирования пропусков тут.",
            "Второе сообщение для тестирования пропусков тут.",
            "Третье сообщение для тестирования пропусков тут.",
        ]
        # Захватили сразу третье — пропустили первое и второе
        idx, matched = verify_message(
            "Третье сообщение для тестирования пропусков тут.",
            expected, 0,
        )
        assert idx == 3
        assert matched is False  # был пропуск


class TestCleanForComparison:
    def test_removes_smart_quotes(self):
        """Убирает умные кавычки."""
        assert clean_for_comparison('\u201cПривет\u201d') == "Привет"
        assert clean_for_comparison('"Привет"') == "Привет"


class TestLoadExpectedMessages:
    def test_load_from_fixture(self, tmp_path):
        """Загрузка ожидаемых сообщений из файла."""
        test_file = tmp_path / "test.md"
        test_file.write_text("Первая строка\n...\nВторая строка\n\n", encoding="utf-8")
        messages = load_expected_messages(test_file)
        assert messages == ["Первая строка", "Вторая строка"]

    def test_load_nonexistent(self, tmp_path):
        """Несуществующий файл возвращает пустой список."""
        assert load_expected_messages(tmp_path / "nope.md") == []


class TestVerifyAgainstRealFile:
    """Интеграционные тесты верификации по реальному Test_File.md."""

    def test_real_file_loads(self, test_file_path):
        """Реальный тестовый файл загружается и содержит сообщения."""
        msgs = load_expected_messages(test_file_path)
        assert len(msgs) == 6, f"Ожидали 6 сообщений, получили {len(msgs)}"

    def test_first_message_verifies(self, test_file_path):
        """Первое сообщение из тестового файла верифицируется корректно."""
        msgs = load_expected_messages(test_file_path)
        captured = '"What is a list comprehension in Python?"'
        idx, matched = verify_message(captured, msgs, 0)
        assert idx == 1
        assert matched is True

    def test_last_message_verifies(self, test_file_path):
        """Последнее сообщение содержит ключевые слова."""
        msgs = load_expected_messages(test_file_path)
        last = msgs[-1]
        assert "outer loop" in last or "inner loop" in last

    def test_sequential_verification(self, test_file_path):
        """Последовательная верификация первых 3 сообщений."""
        msgs = load_expected_messages(test_file_path)
        idx, matched = verify_message(
            '"What is a list comprehension in Python?"', msgs, 0,
        )
        assert idx == 1 and matched
        idx, matched = verify_message(
            "A list comprehension is a concise way to create lists in Python.",
            msgs, idx,
        )
        assert idx == 2 and matched
        idx, matched = verify_message(
            '"Can you show filtering with a list comprehension?"', msgs, idx,
        )
        assert idx == 3 and matched
