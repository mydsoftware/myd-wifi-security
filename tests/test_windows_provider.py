from myd_wifi.providers.windows import parse_interface_output, parse_scan_output


SCAN = """
There are 1 networks currently visible.

SSID 1 : Office WiFi
    Network type            : Infrastructure
    Authentication         : WPA2-Personal
    Encryption             : CCMP
    BSSID 1                 : AA:BB:CC:DD:EE:FF
         Signal             : 87%
         Radio type         : 802.11ac
         Band               : 5 GHz
         Channel            : 36
"""

INTERFACE = """
    Name                   : Wi-Fi
    State                  : connected
    SSID                   : Office WiFi
    BSSID                  : AA:BB:CC:DD:EE:FF
    Radio type             : 802.11ac
    Authentication         : WPA2-Personal
    Cipher                 : CCMP
    Channel                : 36
    Receive rate (Mbps)    : 780
    Transmit rate (Mbps)   : 650
    Signal                 : 92%
"""


def test_parse_windows_scan_output():
    networks = parse_scan_output(SCAN)
    assert len(networks) == 1
    network = networks[0]
    assert network.ssid == "Office WiFi"
    assert network.bssid == "aa:bb:cc:dd:ee:ff"
    assert network.channel == 36
    assert network.signal_percent == 87
    assert "WPA2-Personal" in network.capabilities
    assert network.rssi is None  # percentage must not be mislabeled as dBm


def test_parse_windows_interface_connected():
    info = parse_interface_output(INTERFACE)
    assert info.ssid == "Office WiFi"
    assert info.interface_name == "Wi-Fi"
    assert info.bssid == "aa:bb:cc:dd:ee:ff"
    assert info.negotiated_security == "WPA2-Personal / CCMP"
    assert info.link_speed_mbps == 780
    assert info.channel == 36
    assert info.signal_percent == 92


def test_parse_windows_interface_disconnected():
    info = parse_interface_output("    State : disconnected\n")
    assert info.ssid is None
    assert info.negotiated_security is None
    assert info.negotiated_security_status == "not_available_from_windows_netsh"


def test_shared_report_schema_declares_both_report_types():
    import json
    from pathlib import Path

    schema_path = Path(__file__).parents[1] / "schemas" / "report.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    assert len(schema["oneOf"]) == 2
    assert schema["$defs"]["passiveScanReport"]["properties"]["schema_version"]["const"] == "1.1"
    assert schema["$defs"]["connectionReport"]["properties"]["schema_version"]["const"] == "1.2"



def test_windows_ipv4_provider_parses_powershell_result(monkeypatch):
    from types import SimpleNamespace
    from myd_wifi.providers import windows

    def fake_run(*args, **kwargs):
        return SimpleNamespace(returncode=0, stdout="192.168.1.25\n", stderr="")

    monkeypatch.setattr(windows.subprocess, "run", fake_run)
    assert windows._get_ipv4_address("Wi-Fi", timeout=5) == "192.168.1.25"


def test_windows_ipv4_provider_rejects_invalid_address(monkeypatch):
    from types import SimpleNamespace
    from myd_wifi.providers import windows

    def fake_run(*args, **kwargs):
        return SimpleNamespace(returncode=0, stdout="999.999.1.2\n", stderr="")

    monkeypatch.setattr(windows.subprocess, "run", fake_run)
    assert windows._get_ipv4_address("Wi-Fi", timeout=5) is None
