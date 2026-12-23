"""Passive Wi-Fi discovery with operating-system provider dispatch."""

import json
import shutil
import subprocess
from typing import Any

from .models import Network


class ScanError(RuntimeError):
    """Raised when Wi-Fi scan data cannot be retrieved."""


def scan_raw(timeout: int = 30) -> list[dict[str, Any]]:
    """Read raw scan records from Android Termux:API (compatibility API)."""
    executable = shutil.which("termux-wifi-scaninfo")
    if executable is None:
        raise ScanError(
            "فرمان termux-wifi-scaninfo پیدا نشد. "
            "بسته termux-api و برنامه همراه Termux:API را نصب کنید."
        )
    try:
        result = subprocess.run(
            [executable], capture_output=True, text=True, timeout=timeout, check=False
        )
    except subprocess.TimeoutExpired as exc:
        raise ScanError("مهلت دریافت اطلاعات اسکن Wi-Fi تمام شد.") from exc
    except OSError as exc:
        raise ScanError(f"اجرای Termux:API ناموفق بود: {exc}") from exc
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise ScanError(
            "Android/Termux نتوانست اطلاعات اسکن را ارائه کند. "
            f"جزئیات: {detail or 'خطای نامشخص'}"
        )
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise ScanError("خروجی Termux:API یک JSON معتبر نیست.") from exc
    if not isinstance(payload, list):
        raise ScanError("ساختار خروجی اسکن معتبر نیست؛ انتظار آرایه JSON می‌رفت.")
    return [item for item in payload if isinstance(item, dict)]


def discover_networks(timeout: int = 30) -> list[Network]:
    """Use the native provider selected for the current operating system."""
    from .providers import get_provider

    networks = get_provider().scan_networks(timeout)
    return sorted(
        networks,
        key=lambda n: (n.rssi is None, -(n.rssi or -999), n.ssid.casefold()),
    )
