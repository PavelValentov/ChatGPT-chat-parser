"""Тесты модуля форматирования."""

import re
from pathlib import Path

from src.formatter import format_markdown, save_chat


class TestFormatMarkdown:
    def test_format_markdown(self, sample_messages):
        """Корректный заголовок и разделители."""
        result = format_markdown(sample_messages)
        assert result.startswith("# ChatGPT Export with Step-by-Step Verification\n\n")
        assert result.count("\n\n---\n\n") == len(sample_messages) - 1
        for msg in sample_messages:
            assert msg in result


class TestSaveChat:
    def test_save_chat(self, tmp_path, sample_messages):
        """Создаёт файл с правильным паттерном имени."""
        path = save_chat(sample_messages, dest_folder=tmp_path)
        assert path.exists()
        assert re.match(r"ChatGPT_StepTested_\d{6}\.md", path.name)
        content = path.read_text(encoding="utf-8")
        assert "# ChatGPT Export" in content
