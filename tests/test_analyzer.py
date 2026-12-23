from myd_wifi.analyzer import analyze_network
from myd_wifi.models import Network


def make_network(capabilities):
    return Network(ssid="test", bssid="00:11:22:33:44:55",
                   frequency_mhz=2437, rssi=-50, capabilities=capabilities)


def test_wpa2_ccmp_is_recognized_as_advertised_only():
    result = analyze_network(make_network("[WPA2-PSK-CCMP][RSN-PSK-CCMP][ESS]"))
    assert "WPA2" in result.advertised_security
    assert result.security == result.advertised_security
    assert result.security_evidence_source == "scan_capabilities"
    assert result.negotiated_security is None
    assert "AES_FAMILY" in result.advertised_security
    assert not result.findings


def test_wpa_transition_and_tkip_are_flagged_as_advertised():
    result = analyze_network(make_network(
        "[WPA-PSK-TKIP+CCMP][WPA2-PSK-TKIP+CCMP][RSN-PSK-TKIP+CCMP][ESS]"
    ))
    assert "WPA" in result.advertised_security
    assert "WPA2" in result.advertised_security
    assert "TKIP" in result.advertised_security
    codes = {finding.code for finding in result.findings}
    assert "LEGACY_WPA_ADVERTISED" in codes
    assert "TKIP_ADVERTISED" in codes


def test_wpa3_transition_is_not_mislabeled_as_negotiated():
    result = analyze_network(make_network("[WPA2-PSK-CCMP][WPA3-SAE-CCMP][ESS]"))
    assert "WPA2" in result.advertised_security
    assert "WPA3" in result.advertised_security
    assert result.negotiated_security is None


def test_existing_negotiated_value_is_not_overwritten():
    network = make_network("[WPA2-PSK-CCMP]")
    network.negotiated_security = "WPA3-SAE"
    assert analyze_network(network).negotiated_security == "WPA3-SAE"


def test_wps_is_not_reported_as_confirmed_vulnerability():
    result = analyze_network(make_network("[WPA2-PSK-CCMP][ESS][WPS]"))
    finding = next(f for f in result.findings if f.code == "WPS_ADVERTISED")
    assert finding.severity == "review"
    assert finding.confidence == "limited"


def test_missing_security_marker_is_not_claimed_open():
    result = analyze_network(make_network("[ESS]"))
    assert "NO_SECURITY_MARKER" in result.advertised_security
    assert result.findings[0].severity == "review"
