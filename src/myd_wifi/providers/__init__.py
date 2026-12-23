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
    prefix = os.environ.get("PREFIX", "")
    if sys.platform.startswith("linux") and "/com.termux/" in prefix:
        return TermuxProvider()
    raise RuntimeError(
        f"سیستم‌عامل یا محیط اجرا پشتیبانی‌نشده است: {sys.platform}. "
        "در حال حاضر Windows و Android/Termux پشتیبانی می‌شوند."
    )
