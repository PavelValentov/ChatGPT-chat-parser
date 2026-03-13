"""Управление окном приложения + проверки безопасности.

Использует Quartz и AppKit вместо System Events,
что НЕ требует Accessibility permissions.
"""

import os
import time

from AppKit import NSRunningApplication, NSWorkspace
from Quartz import (
    CGEventSourceKeyState,
    CGWindowListCopyWindowInfo,
    kCGEventSourceStateHIDSystemState,
    kCGNullWindowID,
    kCGWindowListOptionOnScreenOnly,
)

from src.config import ACTIVATE_SLEEP

# Escape key code в macOS
_ESCAPE_KEY_CODE = 0x35


class AppNotActiveError(Exception):
    """Приложение-цель потеряло фокус."""


class UserAbortError(Exception):
    """Пользователь нажал Escape."""


def activate_app(app_name: str) -> None:
    """Активирует (выводит на передний план) указанное приложение."""
    apps = NSRunningApplication.runningApplicationsWithBundleIdentifier_("")
    for app in NSWorkspace.sharedWorkspace().runningApplications():
        if app.localizedName() == app_name:
            app.activateWithOptions_(1 << 1)  # NSApplicationActivateIgnoringOtherApps
            time.sleep(ACTIVATE_SLEEP)
            return
    # Fallback на osascript если NSWorkspace не нашёл
    os.system(f'osascript -e "tell application \\"{app_name}\\" to activate"')
    time.sleep(ACTIVATE_SLEEP)


def get_window_bounds(app_name: str) -> tuple[int, int, int, int] | None:
    """Возвращает (x, y, w, h) первого окна приложения через Quartz.

    Не требует Accessibility permissions.
    """
    windows = CGWindowListCopyWindowInfo(
        kCGWindowListOptionOnScreenOnly, kCGNullWindowID
    )
    if not windows:
        return None

    for w in windows:
        owner = w.get("kCGWindowOwnerName", "")
        # Пропускаем служебные окна (layer != 0)
        if owner == app_name and w.get("kCGWindowLayer", 0) == 0:
            b = w.get("kCGWindowBounds", {})
            if b:
                return (
                    int(b["X"]),
                    int(b["Y"]),
                    int(b["Width"]),
                    int(b["Height"]),
                )
    return None


def get_frontmost_app() -> str | None:
    """Возвращает имя текущего активного приложения через NSWorkspace (мгновенно)."""
    try:
        app = NSWorkspace.sharedWorkspace().frontmostApplication()
        return app.localizedName() if app else None
    except Exception:
        return None


def is_escape_pressed() -> bool:
    """Проверяет, нажата ли клавиша Escape прямо сейчас (через Quartz)."""
    return CGEventSourceKeyState(kCGEventSourceStateHIDSystemState, _ESCAPE_KEY_CODE)


def check_safe_to_click(app_name: str, max_retries: int = 2) -> None:
    """Проверяет Escape и активное окно.

    Если фокус потерян — пытается вернуть приложение на передний план.
    Прерывает только если не удалось вернуть фокус после max_retries попыток.
    """
    if is_escape_pressed():
        raise UserAbortError("Нажат Escape.")

    front = get_frontmost_app()
    if front and front != app_name:
        for attempt in range(max_retries):
            print(f"  [ФОКУС] Активно '{front}', возвращаю {app_name}... (попытка {attempt + 1})")
            activate_app(app_name)
            front = get_frontmost_app()
            if front == app_name:
                return
        raise AppNotActiveError(
            f"Не удалось вернуть фокус на '{app_name}' (активно '{front}')."
        )
