"""پروایدرهای وابسته به سیستم‌عامل برای MYD WiFi Security Auditor."""

import sys

from .windows import WindowsProvider
from .termux import TermuxProvider


def get_provider():
    """انتخاب خودکار پروایدر متناسب با سیستم‌عامل میزبان."""
    if sys.platform == "win32":
        return WindowsProvider()
    if sys.platform.startswith("linux") and "com.termux" in __import__("os").environ.get("PREFIX", ""):
        return TermuxProvider()
    if sys.platform.startswith("linux"):
        return TermuxProvider()
    raise RuntimeError(f"سیستم‌عامل پشتیبانی‌نشده: {sys.platform}")
