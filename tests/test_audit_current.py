from myd_wifi.audit import build_current_audit
from myd_wifi.connection import ConnectionInfo
from myd_wifi.models import Network
from myd_wifi.reporting import build_current_audit_report


def make_network(bssid="aa:bb:cc:dd:ee:ff", ssid="sample"):
    return Network(
        ssid=ssid, bssid=bssid, frequency_mhz=2422, rssi=-45,
        capabilities="[WPA2-PSK-CCMP][RSN-PSK-CCMP][WPS][ESS]",
    )


def test_current_audit_matches_exact_bssid_case_insensitively():
    connection = ConnectionInfo(
        ssid="sample", bssid="AA:BB:CC:DD:EE:FF",
        supplicant_state="COMPLETED",
    )
    result = build_current_audit(connection, [make_network()])
    assert result.match_status == "matched"
    assert result.match_method == "exact_bssid"
    assert result.matched_network["bssid"] == "aa:bb:cc:dd:ee:ff"
    assert "WPA2" in result.matched_network["advertised_security"]
    assert result.matched_network["negotiated_security"] is None
    assert any(f["code"] == "WPS_ADVERTISED" for f in result.matched_network["findings"])


def test_current_audit_does_not_fallback_to_ssid():
    connection = ConnectionInfo(ssid="same-name", bssid="aa:bb:cc:dd:ee:01")
    result = build_current_audit(connection, [make_network(bssid="aa:bb:cc:dd:ee:02", ssid="same-name")])
    assert result.match_status == "not_found_in_scan"
    assert result.matched_network is None


def test_current_audit_reports_missing_bssid():
    result = build_current_audit(ConnectionInfo(ssid="sample"), [make_network()])
    assert result.match_status == "connection_bssid_unavailable"
    assert result.matched_network is None


def test_current_audit_reports_ambiguous_bssid():
    connection = ConnectionInfo(bssid="aa:bb:cc:dd:ee:ff")
    result = build_current_audit(connection, [make_network(), make_network(ssid="duplicate")])
    assert result.match_status == "ambiguous_match"
    assert result.matched_network is None


def test_current_audit_report_keeps_evidence_separate():
    connection = ConnectionInfo(
        ssid="sample", bssid="aa:bb:cc:dd:ee:ff",
        negotiated_security=None,
        negotiated_security_status="not_exposed_by_termux_connectioninfo",
    )
    result = build_current_audit(connection, [make_network()])
    report = build_current_audit_report(result)
    assert report["schema_version"] == "1.3"
    assert report["assessment_type"] == "current_connection_passive_scan_correlation"
    assert report["security_evidence"]["advertised_security"] == ["WPA2", "AES_FAMILY", "WPS_ADVERTISED"]
    assert report["security_evidence"]["negotiated_security"] is None
    assert report["match_status"] == "matched"


def test_audit_current_cli_writes_report(monkeypatch, tmp_path, capsys):
    import json
    from myd_wifi import cli

    connection = ConnectionInfo(
        ssid="sample", bssid="aa:bb:cc:dd:ee:ff",
        supplicant_state="COMPLETED",
    )
    monkeypatch.setattr(cli, "get_connection_info", lambda timeout=15: connection)
    monkeypatch.setattr(cli, "discover_networks", lambda timeout=30: [make_network()])

    output = tmp_path / "audit.json"
    assert cli.main(["audit-current", "--json", str(output)]) == 0
    captured = capsys.readouterr()
    assert "تطبیق موفق" in captured.out
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["match_status"] == "matched"
    assert report["matched_network"]["bssid"] == "aa:bb:cc:dd:ee:ff"
