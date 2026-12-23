"""Command-line interface."""

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .analyzer import analyze_network
from .connection import ConnectionInfoError, get_connection_info
from .models import Network
from .reporting import build_connection_report, build_report, save_json
from .scanner import ScanError, discover_networks


def _format_networks(networks: list[Network]) -> list[str]:
    """Return deterministic, line-separated terminal output."""
    lines = ["MYD WiFi Security Auditor", "=" * 72]
    if not networks:
        lines.append("شبکه‌ای در خروجی اسکن Android پیدا نشد.")
        return lines
    for index, network in enumerate(networks, 1):
        ssid = network.ssid or "<Hidden>"
        advertised = network.advertised_security or network.security
        security = ", ".join(advertised) or "UNKNOWN"
        rssi = f"{network.rssi} dBm" if network.rssi is not None else "N/A"
        channel = str(network.channel) if network.channel is not None else "N/A"
        negotiated = network.negotiated_security or "نامشخص"
        lines.append(
            f"[{index:02}] {ssid} | {network.bssid or 'BSSID نامشخص'} | "
            f"{rssi} | CH {channel} | Advertised: {security} | "
            f"Negotiated: {negotiated}"
        )
        for finding in network.findings:
            lines.append(f"     [{finding.severity.upper()}] {finding.title_fa}")
        if index < len(networks):
            lines.append("")
    return lines


def _format_connection(info) -> list[str]:
    def value(item):
        return str(item) if item is not None else "نامشخص"

    return [
        "MYD WiFi Security Auditor — Current Connection",
        "=" * 72,
        f"SSID: {value(info.ssid)}",
        f"BSSID: {value(info.bssid)}",
        f"IP: {value(info.ip)}",
        f"Frequency: {value(info.frequency_mhz)} MHz",
        f"Link speed: {value(info.link_speed_mbps)} Mbps",
        f"Network ID: {value(info.network_id)}",
        f"Supplicant state: {value(info.supplicant_state)}",
        "Negotiated security: در API فعلی Termux ارائه نمی‌شود",
        "",
        "نکته: COMPLETED وضعیت اتصال احراز‌شده را نشان می‌دهد، نه نوع رمزنگاری مذاکره‌شده.",
    ]


def _print_networks(networks: list[Network]) -> None:
    print("\\n" + "\\n".join(_format_networks(networks)), flush=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="myd-wifi",
        description="شناسایی غیرفعال و تحلیل شواهد امنیتی Wi-Fi در Termux",
    )
    parser.add_argument("--version", action="version", version=__version__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan_parser = subparsers.add_parser("scan", help="اسکن غیرفعال شبکه‌های قابل مشاهده")
    scan_parser.add_argument("--json", dest="json_path", help="مسیر ذخیره گزارش JSON")
    scan_parser.add_argument("--timeout", type=int, default=30)

    analyze_parser = subparsers.add_parser("analyze", help="تحلیل فایل اسکن JSON")
    analyze_parser.add_argument("input", type=Path)
    analyze_parser.add_argument("--json", dest="json_path")

    connection_parser = subparsers.add_parser(
        "connection", help="نمایش اطلاعات اتصال Wi-Fi فعلی همین دستگاه"
    )
    connection_parser.add_argument("--json", dest="json_path")
    connection_parser.add_argument("--timeout", type=int, default=15)

    args = parser.parse_args(argv)
    try:
        if args.command == "connection":
            info = get_connection_info(args.timeout)
            print("\\n" + "\\n".join(_format_connection(info)), flush=True)
            if args.json_path:
                path = save_json(build_connection_report(info), args.json_path)
                print(f"\\nگزارش اتصال ذخیره شد: {path}")
            return 0

        if args.command == "scan":
            networks = [analyze_network(n) for n in discover_networks(args.timeout)]
        else:
            payload = json.loads(args.input.read_text(encoding="utf-8"))
            items = payload.get("networks", payload) if isinstance(payload, dict) else payload
            if not isinstance(items, list):
                raise ValueError("ساختار فایل ورودی معتبر نیست.")
            networks = []
            for item in items:
                network = Network.from_scan_result(item)
                if not network.capabilities and network.advertised_security:
                    network.security = list(network.advertised_security)
                else:
                    analyze_network(network)
                networks.append(network)

        _print_networks(networks)
        if args.json_path:
            path = save_json(build_report(networks), args.json_path)
            print(f"\\nگزارش ذخیره شد: {path}")
        return 0
    except (ScanError, ConnectionInfoError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"خطا: {exc}", file=sys.stderr)
        return 2
