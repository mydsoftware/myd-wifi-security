"""JSON report serialization."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .connection import ConnectionInfo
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
            "negotiated_security": None,
            "status": info.negotiated_security_status,
            "note_fa": "Termux:API نوع رمزنگاری مذاکره‌شده اتصال را در این خروجی ارائه نمی‌کند.",
        },
        "limitations_fa": [
            "این گزارش فقط اطلاعات اتصال فعلی همین دستگاه را می‌خواند.",
            "وضعیت COMPLETED به معنی اتصال برقرار است و نوع رمزنگاری را مشخص نمی‌کند.",
            "هیچ تلاش اتصال، احراز هویت، تغییر تنظیمات یا آزمون تهاجمی انجام نمی‌شود.",
            "IP و BSSID شناسه‌های محلی هستند؛ پیش از اشتراک‌گذاری گزارش آن‌ها را حذف یا ناشناس‌سازی کنید.",
        ],
    }


def save_json(report: dict[str, Any], path: str | Path) -> Path:
    destination = Path(path).expanduser()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\\n",
        encoding="utf-8",
    )
    return destination
