"""Форматирование и сохранение результатов."""

from datetime import datetime
from pathlib import Path

from src.config import DEST_FOLDER


def format_markdown(messages: list[str]) -> str:
    """Формирует markdown-документ с заголовком и разделителями."""
    header = "# ChatGPT Export with Step-by-Step Verification\n\n"
    body = "\n\n---\n\n".join(messages)
    return header + body


def save_chat(messages: list[str], dest_folder: Path = DEST_FOLDER) -> Path:
    """Сохраняет чат в markdown-файл с временной меткой. Возвращает путь."""
    dest_folder.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime('%H%M%S')
    path = dest_folder / f"ChatGPT_StepTested_{ts}.md"
    path.write_text(format_markdown(messages), encoding="utf-8")
    return path
