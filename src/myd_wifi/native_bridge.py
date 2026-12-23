"""اعتبارسنجی داده امنیت اتصال صادرشده از Android Native Companion."""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_SECURITY_TYPES = {
    "OPEN", "WEP", "PSK", "EAP", "SAE", "OWE",
    "WAPI_PSK", "WAPI_CERT", "EAP_WPA3_ENTERPRISE",
    "EAP_WPA3_ENTERPRISE_192_BIT", "PASSPOINT_R1_R2",
    "PASSPOINT_R3", "DPP",
}


def default_bridge_path() -> Path:
    configured = os.environ.get("MYD_WIFI_NATIVE_BRIDGE_PATH")
    if configured:
        return Path(configured).expanduser()
    return Path.home() / "storage" / "shared" / "Download" / "MYD-WiFi" / "current-connection.json"


def read_native_security(
    expected_bssid: str | None,
    path: str | Path | None = None,
    now: datetime | None = None,
    max_age_seconds: int = 300,
) -> tuple[str | None, str]:
    """فقط داده تازه و متعلق به همان BSSID را می‌پذیرد."""
    if not expected_bssid:
        return None, "native_bridge_bssid_unavailable"
    source = Path(path).expanduser() if path is not None else default_bridge_path()
    try:
        payload: Any = json.loads(source.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, "native_bridge_not_found"
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None, "native_bridge_invalid"
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        return None, "native_bridge_invalid"
    if payload.get("provider") != "android-native" or payload.get("security_source") != "WifiInfo.getCurrentSecurityType":
        return None, "native_bridge_invalid"
    bssid = payload.get("bssid")
    if not isinstance(bssid, str) or bssid.lower() != expected_bssid.lower():
        return None, "native_bridge_bssid_mismatch"
    captured = payload.get("captured_at")
    if not isinstance(captured, str):
        return None, "native_bridge_invalid"
    try:
        timestamp = datetime.fromisoformat(captured.replace("Z", "+00:00"))
        if timestamp.tzinfo is None:
            return None, "native_bridge_invalid"
        current = now or datetime.now(timezone.utc)
        age = (current.astimezone(timezone.utc) - timestamp.astimezone(timezone.utc)).total_seconds()
    except (TypeError, ValueError, OverflowError):
        return None, "native_bridge_invalid"
    if age < -60 or age > max_age_seconds:
        return None, "native_bridge_stale"
    security_type = payload.get("security_type")
    if not isinstance(security_type, str) or security_type not in _SECURITY_TYPES:
        return None, "native_bridge_unknown_security"
    return security_type, "provided_by_android_native_wifiinfo"
