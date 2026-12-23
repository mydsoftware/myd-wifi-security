import json

from myd_wifi.models import Network
from myd_wifi.reporting import build_report, save_json


def test_report_round_trip(tmp_path):
    network = Network(
        ssid="sample",
        bssid="00:11:22:33:44:55",
        frequency_mhz=2412,
        rssi=-40,
        capabilities="[WPA2-PSK-CCMP]",
        channel=1,
        security=["WPA2"],
    )
    report = build_report([network])
    path = save_json(report, tmp_path / "nested" / "report.json")
    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert loaded["networks_count"] == 1
    assert loaded["assessment_type"] == "passive_advertisement_analysis"
    assert loaded["networks"][0]["ssid"] == "sample"
