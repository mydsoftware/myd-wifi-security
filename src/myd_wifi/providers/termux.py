"""پروایدر Android/Termux با تکمیل اختیاری شواهد از Native Bridge."""

from dataclasses import replace

from ..connection import _get_termux_connection_info
from ..native_bridge import read_native_security
from ..scanner import scan_raw
from ..models import Network


class TermuxProvider:
    name = "android-termux"

    def scan_networks(self, timeout: int = 30) -> list[Network]:
        items = scan_raw(timeout)
        networks = [Network.from_scan_result(item) for item in items]
        unique: dict[str, Network] = {}
        for network in networks:
            key = network.bssid or f"{network.ssid}:{network.frequency_mhz}"
            old = unique.get(key)
            if old is None or (network.rssi or -999) > (old.rssi or -999):
                unique[key] = network
        return sorted(unique.values(), key=lambda n: (n.rssi is None, -(n.rssi or -999), n.ssid.casefold()))

    def get_connection_info(self, timeout: int = 15):
        info = _get_termux_connection_info(timeout)
        security, status = read_native_security(info.bssid)
        if security is not None:
            return replace(
                info,
                negotiated_security=security,
                negotiated_security_status=status,
                provider="android-termux+android-native",
            )
        if status not in {"native_bridge_not_found", "native_bridge_bssid_unavailable"}:
            return replace(info, negotiated_security_status=status)
        return info
