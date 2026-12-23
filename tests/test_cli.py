from myd_wifi.cli import _format_connection, _format_networks
from myd_wifi.connection import parse_connection_info
from myd_wifi.models import Finding, Network


def test_formatter_separates_networks_and_findings():
    first = Network(
        ssid="first", bssid="00:11:22:33:44:55",
        frequency_mhz=2412, rssi=-45, capabilities="[WPA2-PSK-CCMP]",
        security=["WPA2"], advertised_security=["WPA2"],
        findings=[Finding(code="WPS_ADVERTISED", severity="review",
                          title_fa="نشانگر WPS مشاهده شد", evidence="test")],
    )
    second = Network(
        ssid="second", bssid="00:11:22:33:44:66",
        frequency_mhz=2437, rssi=-60, capabilities="[WPA3-SAE-CCMP]",
        advertised_security=["WPA3"],
    )
    lines = _format_networks([first, second])
    first_index = next(i for i, line in enumerate(lines) if line.startswith("[01]"))
    finding_index = next(i for i, line in enumerate(lines) if "[REVIEW]" in line)
    second_index = next(i for i, line in enumerate(lines) if line.startswith("[02]"))
    assert first_index < finding_index < second_index
    assert lines[second_index - 1] == ""
    assert "Advertised: WPA2" in lines[first_index]
    assert "Negotiated: نامشخص" in lines[first_index]


def test_formatter_handles_empty_scan():
    assert _format_networks([])[-1] == "شبکه‌ای در خروجی اسکن سیستم‌عامل پیدا نشد."


def test_connection_formatter_does_not_infer_negotiated_cipher():
    info = parse_connection_info({"ssid": "my-network", "supplicant_state": "COMPLETED"})
    lines = _format_connection(info)
    assert any("Connection state: COMPLETED" in line for line in lines)
    assert any("نوع رمزنگاری مذاکره‌شده" in line for line in lines)
