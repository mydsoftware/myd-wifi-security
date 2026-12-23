import json
from datetime import datetime, timedelta, timezone

from myd_wifi.native_bridge import read_native_security


def write_payload(path, **overrides):
    payload = {
        "schema_version": 1,
        "provider": "android-native",
        "security_source": "WifiInfo.getCurrentSecurityType",
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "bssid": "aa:bb:cc:dd:ee:ff",
        "security_type": "SAE",
    }
    payload.update(overrides)
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_accepts_fresh_exact_bssid_security(tmp_path):
    path = tmp_path / "bridge.json"
    captured = "2026-12-23T12:00:00Z"
    write_payload(path, captured_at=captured)
    now = datetime(2026, 12, 23, 12, 2, tzinfo=timezone.utc)
    assert read_native_security("AA:BB:CC:DD:EE:FF", path, now) == (
        "SAE", "provided_by_android_native_wifiinfo"
    )


def test_rejects_bssid_mismatch(tmp_path):
    path = tmp_path / "bridge.json"
    write_payload(path, bssid="00:11:22:33:44:55")
    value, status = read_native_security("aa:bb:cc:dd:ee:ff", path)
    assert value is None
    assert status == "native_bridge_bssid_mismatch"


def test_rejects_stale_data(tmp_path):
    path = tmp_path / "bridge.json"
    write_payload(path, captured_at="2026-12-23T12:00:00Z")
    now = datetime(2026, 12, 23, 13, 0, tzinfo=timezone.utc)
    assert read_native_security("aa:bb:cc:dd:ee:ff", path, now)[1] == "native_bridge_stale"


def test_rejects_unknown_security_type(tmp_path):
    path = tmp_path / "bridge.json"
    write_payload(path, security_type="WPA2")
    value, status = read_native_security("aa:bb:cc:dd:ee:ff", path)
    assert value is None
    assert status == "native_bridge_unknown_security"


def test_missing_bridge_is_non_fatal(tmp_path):
    value, status = read_native_security("aa:bb:cc:dd:ee:ff", tmp_path / "missing.json")
    assert value is None
    assert status == "native_bridge_not_found"


def test_rejects_future_timestamp_beyond_clock_skew(tmp_path):
    path = tmp_path / "bridge.json"
    future = (datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat()
    write_payload(path, captured_at=future)
    assert read_native_security("aa:bb:cc:dd:ee:ff", path)[1] == "native_bridge_stale"
