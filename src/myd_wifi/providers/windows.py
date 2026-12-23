"""پروایدر بومی Windows مبتنی بر netsh wlan (فقط خواندنی)."""

from __future__ import annotations

import re
import subprocess
from typing import Any

from ..connection import ConnectionInfo, ConnectionInfoError
from ..models import Network
from ..scanner import ScanError


def _run_netsh(arguments: list[str], timeout: int) -> str:
    try:
        result = subprocess.run(
            ["netsh", *arguments],
            capture_output=True,
            text=True,
            encoding="mbcs",
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as exc:
        raise RuntimeError("فرمان netsh در این Windows پیدا نشد.") from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("مهلت اجرای netsh تمام شد.") from exc
    except OSError as exc:
        raise RuntimeError(f"اجرای netsh ناموفق بود: {exc}") from exc
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise RuntimeError(f"netsh با کد {result.returncode} پایان یافت: {detail}")
    return result.stdout


def _field(line: str, names: tuple[str, ...]) -> str | None:
    match = re.match(r"^\s*([^:]+?)\s*:\s*(.*?)\s*$", line)
    if not match:
        return None
    key = match.group(1).strip().casefold()
    if key in {name.casefold() for name in names}:
        return match.group(2).strip()
    return None


def parse_scan_output(output: str) -> list[Network]:
    """تجزیه خروجی انگلیسی netsh؛ ورودی ناشناخته را بی‌صدا تفسیر نمی‌کند."""
    networks: list[Network] = []
    current_ssid: str | None = None
    authentication = ""
    encryption = ""
    current_bssid: str | None = None
    signal: int | None = None
    channel: int | None = None

    def flush() -> None:
        nonlocal current_bssid, signal, channel
        if current_ssid is not None and current_bssid:
            capabilities = f"[{authentication}][{encryption}]"
            networks.append(Network(
                ssid=current_ssid,
                bssid=current_bssid.lower(),
                frequency_mhz=None,
                rssi=None,
                capabilities=capabilities,
                channel=channel,
                signal_percent=signal,
            ))
        current_bssid, signal, channel = None, None, None

    for line in output.splitlines():
        ssid_match = re.match(r"^\s*SSID\s+\d+\s*:\s*(.*)$", line, re.IGNORECASE)
        if ssid_match:
            flush()
            current_ssid = ssid_match.group(1).strip()
            authentication = ""
            encryption = ""
            continue

        value = _field(line, ("Authentication", "Authentifizierung"))
        if value is not None:
            authentication = value
            continue
        value = _field(line, ("Encryption", "Verschlüsselung"))
        if value is not None:
            encryption = value
            continue
        bssid_match = re.match(r"^\s*BSSID\s+\d+\s*:\s*(.*?)\s*$", line, re.IGNORECASE)
        value = bssid_match.group(1).strip() if bssid_match else _field(line, ("BSSID",))
        if value is not None:
            flush()
            current_bssid = value
            continue
        value = _field(line, ("Channel", "Kanal"))
        if value is not None:
            try:
                channel = int(value)
            except ValueError:
                channel = None
            continue
        value = _field(line, ("Signal",))
        if value is not None:
            # netsh reports percentage, not dBm; do not mislabel it as RSSI.
            match = re.search(r"(\d{1,3})\s*%", value)
            signal = int(match.group(1)) if match else None

    flush()
    if not networks and re.search(r"SSID\s+\d+\s*:", output, re.IGNORECASE):
        raise ScanError("خروجی netsh شبکه دارد اما BSSID قابل‌تجزیه پیدا نشد؛ قالب یا زبان خروجی پشتیبانی نمی‌شود.")
    return networks


def parse_interface_output(output: str) -> ConnectionInfo:
    fields: dict[str, str] = {}
    aliases = {
        "name": ("Name",),
        "state": ("State", "Status"),
        "ssid": ("SSID",),
        "bssid": ("BSSID",),
        "authentication": ("Authentication", "Authentifizierung"),
        "cipher": ("Cipher", "Verschlüsselung"),
        "channel": ("Channel", "Kanal"),
        "signal": ("Signal",),
        "receive": ("Receive rate (Mbps)", "Empfangsrate (Mbit/s)"),
        "transmit": ("Transmit rate (Mbps)", "Übertragungsrate (Mbit/s)"),
    }
    for line in output.splitlines():
        for key, names in aliases.items():
            value = _field(line, names)
            if value is not None:
                fields[key] = value
                break

    state = fields.get("state", "")
    connected = state.casefold() in {"connected", "verbunden"}
    ssid = fields.get("ssid") if connected else None
    bssid = fields.get("bssid") if connected else None
    auth = fields.get("authentication")
    cipher = fields.get("cipher")
    negotiated = f"{auth} / {cipher}" if connected and auth and cipher else None

    rates = []
    for key in ("receive", "transmit"):
        try:
            if key in fields:
                rates.append(int(float(fields[key])))
        except ValueError:
            pass
    signal_match = re.search(r"(\d{1,3})\s*%", fields.get("signal", ""))
    return ConnectionInfo(
        ssid=ssid,
        bssid=bssid.lower() if bssid else None,
        frequency_mhz=None,
        link_speed_mbps=max(rates) if rates else None,
        supplicant_state=state or None,
        negotiated_security=negotiated,
        negotiated_security_status=(
            "available_from_windows_current_interface" if negotiated
            else "not_available_from_windows_netsh"
        ),
        provider="windows-netsh",
        authentication=auth if connected else None,
        cipher=cipher if connected else None,
        channel=int(fields["channel"]) if connected and fields.get("channel", "").isdigit() else None,
        signal_percent=int(signal_match.group(1)) if connected and signal_match else None,
        interface_name=fields.get("name"),
    )


def _get_ipv4_address(interface_name: str, timeout: int) -> str | None:
    """Read the active interface IPv4 address using invariant PowerShell cmdlets."""
    safe_name = interface_name.replace("'", "''")
    script = (
        "$ErrorActionPreference='Stop'; "
        f"$adapter=Get-NetAdapter -Name '{safe_name}' -ErrorAction Stop | Select-Object -First 1; "
        "if ($null -ne $adapter) { "
        "$address=Get-NetIPAddress -InterfaceIndex $adapter.ifIndex -AddressFamily IPv4 "
        "-AddressState Preferred -ErrorAction SilentlyContinue | "
        "Where-Object { $_.IPAddress -notlike '169.254.*' } | "
        "Select-Object -First 1 -ExpandProperty IPAddress; "
        "if ($address) { Write-Output $address } }"
    )
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=timeout, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    for line in result.stdout.splitlines():
        candidate = line.strip()
        if re.fullmatch(r"(?:\d{1,3}\.){3}\d{1,3}", candidate):
            octets = [int(part) for part in candidate.split(".")]
            if all(0 <= part <= 255 for part in octets):
                return candidate
    return None


class WindowsProvider:
    name = "windows-netsh"

    def scan_networks(self, timeout: int = 30) -> list[Network]:
        try:
            output = _run_netsh(["wlan", "show", "networks", "mode=bssid"], timeout)
            return parse_scan_output(output)
        except RuntimeError as exc:
            raise ScanError(str(exc)) from exc

    def get_connection_info(self, timeout: int = 15) -> ConnectionInfo:
        try:
            output = _run_netsh(["wlan", "show", "interfaces"], timeout)
            info = parse_interface_output(output)
            if info.interface_name and info.ssid:
                info.ip = _get_ipv4_address(info.interface_name, timeout)
            return info
        except RuntimeError as exc:
            raise ConnectionInfoError(str(exc)) from exc
