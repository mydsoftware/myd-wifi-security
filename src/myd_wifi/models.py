"""Typed data structures used by discovery and analysis."""

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class Finding:
    code: str
    severity: str
    title_fa: str
    evidence: str
    confidence: str = "limited"
    recommendation_fa: str = ""


@dataclass(slots=True)
class Network:
    ssid: str
    bssid: str
    frequency_mhz: int | None
    rssi: int | None
    capabilities: str
    channel: int | None = None
    channel_bandwidth_mhz: str | None = None
    # Backward-compatible alias for advertised_security.
    security: list[str] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    advertised_security: list[str] = field(default_factory=list)
    # None means the Android scan did not provide negotiated connection data.
    negotiated_security: str | None = None
    security_evidence_source: str = "scan_capabilities"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_scan_result(cls, item: dict[str, Any]) -> "Network":
        frequency = _optional_int(item.get("frequency_mhz"))
        advertised = item.get("advertised_security", item.get("security", []))
        return cls(
            ssid=str(item.get("ssid") or ""),
            bssid=str(item.get("bssid") or "").lower(),
            frequency_mhz=frequency,
            rssi=_optional_int(item.get("rssi")),
            capabilities=str(item.get("capabilities") or ""),
            channel=frequency_to_channel(frequency),
            channel_bandwidth_mhz=(
                str(item["channel_bandwidth_mhz"])
                if item.get("channel_bandwidth_mhz") is not None
                else None
            ),
            security=list(advertised) if isinstance(advertised, list) else [],
            advertised_security=list(advertised) if isinstance(advertised, list) else [],
            negotiated_security=(
                str(item["negotiated_security"])
                if item.get("negotiated_security") is not None
                else None
            ),
            security_evidence_source=str(
                item.get("security_evidence_source") or "scan_capabilities"
            ),
        )


def _optional_int(value: Any) -> int | None:
    try:
        return int(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def frequency_to_channel(frequency_mhz: int | None) -> int | None:
    if frequency_mhz is None:
        return None
    if 2412 <= frequency_mhz <= 2472 and (frequency_mhz - 2407) % 5 == 0:
        return (frequency_mhz - 2407) // 5
    if frequency_mhz == 2484:
        return 14
    if 5000 <= frequency_mhz <= 5900 and (frequency_mhz - 5000) % 5 == 0:
        return (frequency_mhz - 5000) // 5
    if 5955 <= frequency_mhz <= 7115 and (frequency_mhz - 5950) % 5 == 0:
        return (frequency_mhz - 5950) // 5
    return None
