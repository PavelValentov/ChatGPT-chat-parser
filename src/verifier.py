"""Верификация захваченных сообщений по эталонному файлу."""

from pathlib import Path


def load_expected_messages(test_file: Path) -> list[str]:
    """Загружает список ожидаемых фраз из тестового файла."""
    if not test_file.exists():
        return []
    with open(test_file, "r", encoding="utf-8") as f:
        lines = [
            line.strip()
            for line in f.readlines()
            if line.strip() and line.strip() != "..."
        ]
    return lines


def clean_for_comparison(text: str) -> str:
    """Убирает умные кавычки и обычные кавычки для сравнения."""
    return (
        text.replace('"', '')
        .replace('\u201c', '')
        .replace('\u201d', '')
        .strip()
    )


def verify_message(
    captured: str, expected_list: list[str], current_idx: int
) -> tuple[int, bool]:
    """Проверяет захваченное сообщение по списку ожидаемых.

    Возвращает (новый_индекс, совпало).
    Если текущее expected не совпало — ищет среди следующих 5,
    чтобы обнаружить пропуски.
    """
    if current_idx >= len(expected_list):
        return current_idx, True

    clean_captured = clean_for_comparison(captured)

    # Проверяем текущий ожидаемый
    clean_expected = clean_for_comparison(expected_list[current_idx])
    if clean_expected[:50] in clean_captured:
        print(f"  [VERIFIED {current_idx + 1}/{len(expected_list)}] ✓")
        return current_idx + 1, True

    # Не совпало — ищем среди ВСЕХ оставшихся (обнаружение пропуска)
    remaining = len(expected_list) - current_idx - 1
    for offset in range(1, remaining + 1):
        check_idx = current_idx + offset
        clean_check = clean_for_comparison(expected_list[check_idx])
        if clean_check[:50] in clean_captured:
            skipped = offset
            print(f"  [SKIP!] Пропущено {skipped} сообщ. (ожидали #{current_idx + 1}, нашли #{check_idx + 1})")
            for s in range(current_idx, check_idx):
                print(f"    ПРОПУЩЕНО #{s + 1}: {expected_list[s][:60]}...")
            return check_idx + 1, False

    # Совсем не нашли — сообщение не из expected (дополнительное в чате)
    print(f"  [EXTRA] Сообщение не из тестового файла (ожидали #{current_idx + 1})")
    return current_idx, True
