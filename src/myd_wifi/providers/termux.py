"""پروایدر Android/Termux؛ منطق موجود را پشت قرارداد مشترک قرار می‌دهد."""

from ..connection import _get_termux_connection_info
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
        return _get_termux_connection_info(timeout)
