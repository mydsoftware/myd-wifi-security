"""JSON report serialization."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .connection import ConnectionInfo
from .audit import CurrentAudit
from .models import Network


def build_report(networks: list[Network]) -> dict[str, Any]:
    return {
        "schema_version": "1.1",
        "project": "MYD WiFi Security Auditor",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "assessment_type": "passive_advertisement_analysis",
        "networks_count": len(networks),
        "security_evidence": {
            "advertised": "Derived from access-point scan capabilities.",
            "negotiated": None,
            "negotiated_status": "not_available_from_passive_scan",
        },
        "networks": [network.to_dict() for network in networks],
        "limitations_fa": [
            "فیلد advertised_security فقط قابلیت‌های اعلام‌شده در نتیجه اسکن را نشان می‌دهد.",
            "فیلد negotiated_security در اسکن غیرفعال شبکه‌های اطراف قابل تعیین نیست و خالی می‌ماند.",
            "فیلد security برای سازگاری با گزارش‌های نسخه 1.0 حفظ شده و معادل advertised_security است.",
            "این اطلاعات وضعیت مذاکره‌شده اتصال یا آسیب‌پذیری قطعی را اثبات نمی‌کنند.",
            "نشانگر WPS به‌تنهایی اثبات آسیب‌پذیری WPS نیست.",
            "اسکن غیرفعال انجام شده و هیچ تلاش احراز هویت یا اتصال صورت نگرفته است.",
        ],
    }


def build_connection_report(info: ConnectionInfo) -> dict[str, Any]:
    return {
        "schema_version": "1.2",
        "project": "MYD WiFi Security Auditor",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "assessment_type": "current_device_connection_diagnostics",
        "connection": info.to_dict(),
        "security_evidence": {
            "negotiated_security": info.negotiated_security,
            "status": info.negotiated_security_status,
            "note_fa": (
                "اطلاعات امنیت اتصال از Android WifiInfo یا رابط متصل Windows دریافت شده است."
                if info.negotiated_security is not None
                else "Provider نوع امنیت مذاکره‌شده را در این خروجی ارائه نکرده است."
            ),
        },
        "limitations_fa": [
            "این گزارش فقط اطلاعات اتصال فعلی همین دستگاه را می‌خواند.",
            "وضعیت اتصال به‌تنهایی نوع رمزنگاری را مشخص نمی‌کند.",
            "در Android، Termux:API به‌تنهایی نوع امنیت مذاکره‌شده را ارائه نمی‌کند؛ Native Bridge اختیاری از WifiInfo استفاده می‌کند.",
            "در Windows، Authentication و Cipher فقط در صورت ارائه خروجی رابط متصل ثبت می‌شوند.",
            "هیچ تلاش اتصال، احراز هویت، تغییر تنظیمات یا آزمون تهاجمی انجام نمی‌شود.",
            "IP و BSSID شناسه‌های محلی هستند؛ پیش از اشتراک‌گذاری گزارش آن‌ها را حذف یا ناشناس‌سازی کنید.",
        ],
    }


def build_current_audit_report(result: CurrentAudit) -> dict[str, Any]:
    matched = result.matched_network
    negotiated = result.connection.get("negotiated_security")
    return {
        "schema_version": "1.3",
        "project": "MYD WiFi Security Auditor",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "assessment_type": "current_connection_passive_scan_correlation",
        "match_status": result.match_status,
        "match_method": result.match_method,
        "scan_networks_count": result.scan_networks_count,
        "connection": result.connection,
        "matched_network": matched,
        "security_evidence": {
            "advertised_security": matched.get("advertised_security") if matched else None,
            "negotiated_security": negotiated,
            "negotiated_status": result.connection.get("negotiated_security_status"),
            "note_fa": "قابلیت‌های امنیتی از اسکن Access Point آمده‌اند؛ negotiated_security فقط از Provider اتصال و در صورت ارائه معتبر ثبت می‌شود.",
        },
        "limitations_fa": [
            "تطبیق فقط با برابری دقیق BSSID انجام می‌شود؛ SSID و قدرت سیگنال برای حدس شبکه استفاده نمی‌شوند.",
            "not_found_in_scan به معنی ناامن بودن شبکه یا قطع اتصال نیست؛ ممکن است AP در اسکن فعلی دیده نشده باشد.",
            "advertised_security قابلیت‌های اعلام‌شده Access Point است و نوع امنیت مذاکره‌شده اتصال را اثبات نمی‌کند.",
            "در Android، negotiated_security فقط با خروجی تازه Android Native Bridge و تطبیق دقیق BSSID از WifiInfo.getCurrentSecurityType ثبت می‌شود؛ Termux:API به‌تنهایی این مقدار را ارائه نمی‌کند.",
            "مقدار PSK به‌تنهایی بین WPA و WPA2 تمایز نمی‌گذارد و به WPA2 تبدیل نمی‌شود.",
            "هیچ تلاش اتصال، احراز هویت، تغییر تنظیمات یا آزمون تهاجمی انجام نمی‌شود.",
            "گزارش ممکن است شامل SSID، BSSID و IP محلی باشد؛ پیش از اشتراک‌گذاری آن‌ها را ناشناس‌سازی کنید.",
        ],
    }


def save_json(report: dict[str, Any], path: str | Path) -> Path:
    destination = Path(path).expanduser()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return destination
