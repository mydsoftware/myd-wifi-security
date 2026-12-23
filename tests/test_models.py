from myd_wifi.models import Network, frequency_to_channel


def test_frequency_to_channel_24ghz():
    assert frequency_to_channel(2412) == 1
    assert frequency_to_channel(2437) == 6
    assert frequency_to_channel(2484) == 14


def test_frequency_to_channel_5ghz():
    assert frequency_to_channel(5745) == 149


def test_frequency_to_channel_invalid():
    assert frequency_to_channel(None) is None
    assert frequency_to_channel(2300) is None


def test_network_normalizes_scan_result():
    network = Network.from_scan_result({
        "ssid": "Example",
        "bssid": "AA:BB:CC:DD:EE:FF",
        "frequency_mhz": 2437,
        "rssi": "-42",
        "capabilities": "[WPA2-PSK-CCMP][ESS]",
    })
    assert network.bssid == "aa:bb:cc:dd:ee:ff"
    assert network.channel == 6
    assert network.rssi == -42



def test_signal_percent_field_preserves_legacy_positional_constructor_order():
    network = Network("legacy", "00:11:22:33:44:55", 2412, -50, "[WPA2]", 1, None, ["WPA2"])
    assert network.security == ["WPA2"]
    assert network.signal_percent is None
