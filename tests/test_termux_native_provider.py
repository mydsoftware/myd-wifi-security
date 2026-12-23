from myd_wifi.connection import ConnectionInfo
from myd_wifi.providers import termux


def test_termux_provider_merges_native_security_for_same_connection(monkeypatch):
    base = ConnectionInfo(bssid="aa:bb:cc:dd:ee:ff")
    monkeypatch.setattr(termux, "_get_termux_connection_info", lambda timeout: base)
    monkeypatch.setattr(
        termux, "read_native_security",
        lambda bssid: ("SAE", "provided_by_android_native_wifiinfo"),
    )

    result = termux.TermuxProvider().get_connection_info()
    assert result.negotiated_security == "SAE"
    assert result.negotiated_security_status == "provided_by_android_native_wifiinfo"
    assert result.provider == "android-termux+android-native"


def test_termux_provider_keeps_security_unknown_when_bridge_missing(monkeypatch):
    base = ConnectionInfo(bssid="aa:bb:cc:dd:ee:ff")
    monkeypatch.setattr(termux, "_get_termux_connection_info", lambda timeout: base)
    monkeypatch.setattr(
        termux, "read_native_security",
        lambda bssid: (None, "native_bridge_not_found"),
    )

    result = termux.TermuxProvider().get_connection_info()
    assert result.negotiated_security is None
    assert result.negotiated_security_status == "not_exposed_by_termux_connectioninfo"
    assert result.provider == "android-termux"


def test_termux_provider_surfaces_bridge_bssid_mismatch(monkeypatch):
    base = ConnectionInfo(bssid="aa:bb:cc:dd:ee:ff")
    monkeypatch.setattr(termux, "_get_termux_connection_info", lambda timeout: base)
    monkeypatch.setattr(
        termux, "read_native_security",
        lambda bssid: (None, "native_bridge_bssid_mismatch"),
    )

    result = termux.TermuxProvider().get_connection_info()
    assert result.negotiated_security is None
    assert result.negotiated_security_status == "native_bridge_bssid_mismatch"
