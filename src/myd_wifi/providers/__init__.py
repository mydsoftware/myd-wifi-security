"""پروایدرهای وابسته به سیستم‌عامل برای MYD WiFi Security Auditor."""

import os
import sys

from .base import WiFiProvider
from .windows import WindowsProvider
from .termux import TermuxProvider


def get_provider() -> WiFiProvider:
    """انتخاب خودکار پروایدر متناسب با سیستم‌عامل میزبان."""
    if sys.platform == "win32":
        return WindowsProvider()
    prefix = os.environ.get("PREFIX") or os.environ.get("TERMUX__PREFIX", "")
    is_android = sys.platform == "android" or sys.platform.startswith("linux")
    is_termux = (
        "/com.termux/" in prefix
        or bool(os.environ.get("TERMUX_VERSION"))
        or bool(os.environ.get("TERMUX__PREFIX"))
    )
    if is_android and is_termux:
        return TermuxProvider()
    raise RuntimeError(
        f"سیستم‌عامل یا محیط اجرا پشتیبانی‌نشده است: {sys.platform}. "
        "در حال حاضر Windows و Android/Termux پشتیبانی می‌شوند."
    )
