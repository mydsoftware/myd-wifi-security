"""Read-only diagnostics for the Wi-Fi connection owned by this device."""

import json
import shutil
import subprocess
from dataclasses import asdict, dataclass
from typing import Any


class ConnectionInfoError(RuntimeError):
    """Raised when connection information cannot be retrieved."""


@dataclass(slots=True)
class ConnectionInfo:
    ssid: str | None = None
    bssid: str | None = None
    ip: str | None = None
    frequency_mhz: int | None = None
    link_speed_mbps: int | None = None
    network_id: int | None = None
    supplicant_state: str | None = None
    negotiated_security: str | None = None
    negotiated_security_status: str = "not_exposed_by_termux_connectioninfo"
    provider: str = "android-termux"
    authentication: str | None = None
    cipher: str | None = None
    channel: int | None = None
    signal_percent: int | None = None
    interface_name: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _optional_int(value: Any) -> int | None:
    try:
        return int(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def parse_connection_info(payload: Any) -> ConnectionInfo:
    if not isinstance(payload, dict):
        raise ConnectionInfoError("ساختار اطلاعات اتصال Wi-Fi معتبر نیست؛ انتظار JSON object می‌رفت.")
    ssid, bssid = payload.get("ssid"), payload.get("bssid")
    state, ip = payload.get("supplicant_state"), payload.get("ip")
    return ConnectionInfo(
        ssid=str(ssid) if ssid not in (None, "", "<unknown ssid>") else None,
        bssid=str(bssid).lower() if bssid not in (None, "", "02:00:00:00:00:00") else None,
        ip=str(ip) if ip not in (None, "") else None,
        frequency_mhz=_optional_int(payload.get("frequency_mhz", payload.get("frequency"))),
        link_speed_mbps=_optional_int(payload.get("link_speed_mbps", payload.get("link_speed"))),
        network_id=_optional_int(payload.get("network_id")),
        supplicant_state=str(state) if state not in (None, "") else None,
    )


def _get_termux_connection_info(timeout: int = 15) -> ConnectionInfo:
    executable = shutil.which("termux-wifi-connectioninfo")
    if executable is None:
        raise ConnectionInfoError(
            "فرمان termux-wifi-connectioninfo پیدا نشد. بسته termux-api و برنامه همراه Termux:API را نصب کنید."
        )
    try:
        result = subprocess.run(
            [executable], capture_output=True, text=True, timeout=timeout, check=False
        )
    except subprocess.TimeoutExpired as exc:
        raise ConnectionInfoError("مهلت دریافت اطلاعات اتصال Wi-Fi تمام شد.") from exc
    except OSError as exc:
        raise ConnectionInfoError(f"اجرای Termux:API ناموفق بود: {exc}") from exc
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise ConnectionInfoError(
            f"Android/Termux نتوانست اطلاعات اتصال را ارائه کند: {detail or 'خطای نامشخص'}"
        )
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise ConnectionInfoError("خروجی اطلاعات اتصال JSON معتبر نیست.") from exc
    return parse_connection_info(payload)


def get_connection_info(timeout: int = 15) -> ConnectionInfo:
    """دریافت اطلاعات اتصال از Provider سیستم‌عامل جاری."""
    from .providers import get_provider

    return get_provider().get_connection_info(timeout)
