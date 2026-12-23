"""Command-line interface."""

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .analyzer import analyze_network
from .models import Network
from .reporting import build_report, save_json
from .scanner import ScanError, discover_networks


def _print_networks(networks: list[Network]) -> None:
    print("\nMYD WiFi Security Auditor")
    print("=" * 72)
    if not networks:
        print("شبکه‌ای در خروجی اسکن Android پیدا نشد.")
        return
    for index, network in enumerate(networks, 1):
        ssid = network.ssid or "<Hidden>"
        security = ", ".join(network.security) or "UNKNOWN"
        rssi = f"{network.rssi} dBm" if network.rssi is not None else "N/A"
        channel = str(network.channel) if network.channel is not None else "N/A"
        print(
            f"[{index:02}] {ssid} | {network.bssid or 'BSSID نامشخص'} | "
            f"{rssi} | CH {channel} | {security}"
        )
        for finding in network.findings:
            print(f"     [{finding.severity.upper()}] {finding.title_fa}")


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

    args = parser.parse_args(argv)

    try:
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
                # Rehydrate already-normalized model fields from our own reports.
                if "capabilities" not in item and item.get("security"):
                    network.security = list(item["security"])
                    network.findings = []
                else:
                    analyze_network(network)
                networks.append(network)

        _print_networks(networks)
        if args.json_path:
            path = save_json(build_report(networks), args.json_path)
            print(f"\nگزارش ذخیره شد: {path}")
        return 0
    except (ScanError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"خطا: {exc}", file=sys.stderr)
        return 2
