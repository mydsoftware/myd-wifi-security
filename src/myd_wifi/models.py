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
    security: list[str] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_scan_result(cls, item: dict[str, Any]) -> "Network":
        frequency = _optional_int(item.get("frequency_mhz"))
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
