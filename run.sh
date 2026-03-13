#!/usr/bin/env bash
# ChatGPT Screen Reader — запуск экстрактора чата
# Использование: ./run.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Проверка Python
if ! command -v python3 &>/dev/null; then
    echo "❌ Python3 не найден. Установите: brew install python"
    exit 1
fi

# Проверка зависимостей
python3 -c "import pyautogui, pyperclip" 2>/dev/null || {
    echo "📦 Устанавливаю зависимости..."
    pip3 install -r requirements.txt
}

# Проверка ChatGPT.app
if ! pgrep -x "ChatGPT" &>/dev/null; then
    echo "⚠️  ChatGPT.app не запущен. Откройте приложение и нужный чат."
    echo "   Нажмите Enter когда будете готовы..."
    read -r
fi

echo "🚀 Запуск ChatGPT Screen Reader..."
echo "   Нажмите Escape для прерывания (собранные сообщения будут сохранены)"
echo ""

python3 -m src.extractor
