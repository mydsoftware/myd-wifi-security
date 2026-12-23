"""Cross-platform command-line interface."""

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .analyzer import analyze_network
from .audit import build_current_audit
from .connection import ConnectionInfoError, get_connection_info
from .models import Network
from .reporting import build_connection_report, build_current_audit_report, build_report, save_json
from .scanner import ScanError, discover_networks


def _format_networks(networks: list[Network]) -> list[str]:
    """Return deterministic, line-separated terminal output."""
    lines = ["MYD WiFi Security Auditor", "=" * 72]
    if not networks:
        lines.append("شبکه‌ای در خروجی اسکن سیستم‌عامل پیدا نشد.")
        return lines
    for index, network in enumerate(networks, 1):
        ssid = network.ssid or "<Hidden>"
        advertised = network.advertised_security or network.security
        security = ", ".join(advertised) or "UNKNOWN"
        rssi = f"{network.rssi} dBm" if network.rssi is not None else (f"{network.signal_percent}%" if network.signal_percent is not None else "N/A")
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

    signal = f"{info.signal_percent}%" if info.signal_percent is not None else "نامشخص"
    lines = [
        "MYD WiFi Security Auditor — Current Connection",
        "=" * 72,
        f"Provider: {value(info.provider)}",
        f"SSID: {value(info.ssid)}",
        f"BSSID: {value(info.bssid)}",
        f"IP: {value(info.ip)}",
        f"Frequency: {value(info.frequency_mhz)} MHz",
        f"Channel: {value(info.channel)}",
        f"Link speed: {value(info.link_speed_mbps)} Mbps",
        f"Signal: {signal}",
        f"Connection state: {value(info.supplicant_state)}",
        f"Negotiated security: {value(info.negotiated_security)}",
    ]
    if info.provider == "android-termux":
        lines.extend([
            "",
            "نکته: Termux:API نوع رمزنگاری مذاکره‌شده را در این مسیر ارائه نمی‌کند.",
            "وضعیت اتصال به‌تنهایی مدرک نوع رمزنگاری نیست.",
        ])
    elif info.negotiated_security is None:
        lines.extend(["", "نوع امنیت مذاکره‌شده از خروجی Windows قابل تعیین نبود."])
    return lines


def _print_networks(networks: list[Network]) -> None:
    print("\n" + "\n".join(_format_networks(networks)), flush=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="myd-wifi",
        description="شناسایی غیرفعال و تحلیل شواهد امنیتی Wi-Fi در Windows و Android/Termux",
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

    audit_parser = subparsers.add_parser(
        "audit-current", help="تطبیق BSSID اتصال فعلی با اسکن غیرفعال"
    )
    audit_parser.add_argument("--json", dest="json_path", help="مسیر ذخیره گزارش یکپارچه JSON")
    audit_parser.add_argument("--timeout", type=int, default=30)

    args = parser.parse_args(argv)
    try:
        if args.command == "audit-current":
            connection = get_connection_info(timeout=15)
            scanned = [analyze_network(n) for n in discover_networks(args.timeout)]
            result = build_current_audit(connection, scanned)
            report = build_current_audit_report(result)
            status_labels = {
                "matched": "تطبیق موفق",
                "not_found_in_scan": "BSSID اتصال در اسکن پیدا نشد",
                "connection_bssid_unavailable": "BSSID اتصال در دسترس نیست",
                "ambiguous_match": "چند نتیجه با BSSID یکسان پیدا شد",
            }
            print("\nMYD WiFi Security Auditor — Current Network Audit")
            print("=" * 72)
            print(f"وضعیت تطبیق: {status_labels[result.match_status]}")
            print(f"روش تطبیق: {result.match_method}")
            print(f"تعداد شبکه‌های اسکن‌شده: {result.scan_networks_count}")
            if result.matched_network:
                item = result.matched_network
                print(f"SSID: {item['ssid'] or '<Hidden>'}")
                print(f"BSSID: {item['bssid']}")
                print(f"Channel: {item['channel'] if item['channel'] is not None else 'نامشخص'}")
                print("Advertised security: " + (", ".join(item['advertised_security']) or "UNKNOWN"))
                print("Negotiated security: " + (connection.negotiated_security or "نامشخص"))
                for finding in item["findings"]:
                    print(f"[{finding['severity'].upper()}] {finding['title_fa']}")
            else:
                print("هیچ شبکه‌ای بر اساس حدس SSID یا قدرت سیگنال انتخاب نشد.")
            if args.json_path:
                path = save_json(report, args.json_path)
                print(f"\nگزارش ممیزی ذخیره شد: {path}")
            return 0

        if args.command == "connection":
            info = get_connection_info(args.timeout)
            print("\n" + "\n".join(_format_connection(info)), flush=True)
            if args.json_path:
                path = save_json(build_connection_report(info), args.json_path)
                print(f"\nگزارش اتصال ذخیره شد: {path}")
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
            print(f"\nگزارش ذخیره شد: {path}")
        return 0
    except (ScanError, ConnectionInfoError, RuntimeError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"خطا: {exc}", file=sys.stderr)
        return 2
