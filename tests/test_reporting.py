import json

from myd_wifi.models import Network
from myd_wifi.reporting import build_report, save_json


def test_report_round_trip(tmp_path):
    network = Network(
        ssid="sample", bssid="00:11:22:33:44:55",
        frequency_mhz=2412, rssi=-40, capabilities="[WPA2-PSK-CCMP]",
        channel=1, security=["WPA2"], advertised_security=["WPA2"],
    )
    report = build_report([network])
    path = save_json(report, tmp_path / "nested" / "report.json")
    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert loaded["networks_count"] == 1
    assert loaded["assessment_type"] == "passive_advertisement_analysis"
    assert loaded["schema_version"] == "1.1"
    assert loaded["security_evidence"]["negotiated"] is None
    assert loaded["security_evidence"]["negotiated_status"] == "not_available_from_passive_scan"
    assert loaded["networks"][0]["ssid"] == "sample"
    assert loaded["networks"][0]["advertised_security"] == ["WPA2"]
    assert loaded["networks"][0]["negotiated_security"] is None
    assert loaded["networks"][0]["security"] == ["WPA2"]


def test_legacy_report_security_field_is_readable():
    network = Network.from_scan_result({
        "ssid": "legacy", "bssid": "00:11:22:33:44:55",
        "security": ["WPA2", "AES_FAMILY"],
    })
    assert network.advertised_security == ["WPA2", "AES_FAMILY"]
    assert network.security == network.advertised_security


def test_connection_report_marks_negotiated_security_unavailable():
    from myd_wifi.connection import parse_connection_info
    from myd_wifi.reporting import build_connection_report

    report = build_connection_report(parse_connection_info({
        "ssid": "private-network", "supplicant_state": "COMPLETED"
    }))
    assert report["assessment_type"] == "current_device_connection_diagnostics"
    assert report["security_evidence"]["negotiated_security"] is None
    assert report["connection"]["supplicant_state"] == "COMPLETED"


def test_windows_negotiated_security_is_preserved_in_connection_report():
    from myd_wifi.connection import ConnectionInfo
    from myd_wifi.reporting import build_connection_report

    info = ConnectionInfo(
        ssid="office", provider="windows-netsh",
        negotiated_security="WPA2-Personal / CCMP",
        negotiated_security_status="available_from_windows_current_interface",
        authentication="WPA2-Personal", cipher="CCMP",
    )
    report = build_connection_report(info)
    assert report["security_evidence"]["negotiated_security"] == "WPA2-Personal / CCMP"
    assert report["security_evidence"]["status"] == "available_from_windows_current_interface"
