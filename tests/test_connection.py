import json

import pytest

from myd_wifi.connection import ConnectionInfoError, parse_connection_info


def test_parse_connection_info_normalizes_fields():
    info = parse_connection_info({
        "ssid": "MY_WIFI", "bssid": "AA:BB:CC:DD:EE:FF",
        "ip": "192.168.1.10", "frequency_mhz": 5180,
        "link_speed_mbps": 433, "network_id": 7,
        "supplicant_state": "COMPLETED",
    })
    assert info.ssid == "MY_WIFI"
    assert info.bssid == "aa:bb:cc:dd:ee:ff"
    assert info.frequency_mhz == 5180
    assert info.link_speed_mbps == 433
    assert info.supplicant_state == "COMPLETED"
    assert info.negotiated_security is None
    assert info.negotiated_security_status == "not_exposed_by_termux_connectioninfo"


def test_parse_connection_info_supports_android_key_variants():
    info = parse_connection_info({"frequency": "2437", "link_speed": "144"})
    assert info.frequency_mhz == 2437
    assert info.link_speed_mbps == 144


def test_parse_connection_info_hides_android_unknown_values():
    info = parse_connection_info({
        "ssid": "<unknown ssid>", "bssid": "02:00:00:00:00:00",
        "ip": "", "supplicant_state": "",
    })
    assert info.ssid is None
    assert info.bssid is None
    assert info.ip is None
    assert info.supplicant_state is None


def test_parse_connection_info_rejects_non_object():
    with pytest.raises(ConnectionInfoError):
        parse_connection_info([])


def test_connection_info_is_json_serializable():
    info = parse_connection_info({"ssid": "test"})
    assert json.dumps(info.to_dict())
