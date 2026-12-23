"""هم‌بستگی فقط‌خواندنی اتصال فعلی با نتایج اسکن غیرفعال."""

from dataclasses import dataclass
import re
from typing import Any

from .analyzer import analyze_network
from .connection import ConnectionInfo
from .models import Network


_BSSID_RE = re.compile(r"^(?:[0-9a-f]{2}:){5}[0-9a-f]{2}$", re.IGNORECASE)


@dataclass(slots=True)
class CurrentAudit:
    match_status: str
    match_method: str
    connection: dict[str, Any]
    scan_networks_count: int
    matched_network: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "match_status": self.match_status,
            "match_method": self.match_method,
            "connection": self.connection,
            "scan_networks_count": self.scan_networks_count,
            "matched_network": self.matched_network,
        }


def _normalize_bssid(value: str | None) -> str | None:
    if not isinstance(value, str):
        return None
    candidate = value.strip().lower()
    return candidate if _BSSID_RE.fullmatch(candidate) else None


def build_current_audit(connection: ConnectionInfo, networks: list[Network]) -> CurrentAudit:
    """Match only by exact BSSID; never guess using SSID or signal strength."""
    target = _normalize_bssid(connection.bssid)
    if target is None:
        status = "connection_bssid_unavailable"
        matches: list[Network] = []
    else:
        matches = [network for network in networks if _normalize_bssid(network.bssid) == target]
        status = "not_found_in_scan" if not matches else "matched" if len(matches) == 1 else "ambiguous_match"

    matched = None
    if status == "matched":
        matched = analyze_network(matches[0]).to_dict()

    return CurrentAudit(
        match_status=status,
        match_method="exact_bssid",
        connection=connection.to_dict(),
        scan_networks_count=len(networks),
        matched_network=matched,
    )
