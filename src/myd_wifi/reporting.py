"""JSON report serialization."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .models import Network


def build_report(networks: list[Network]) -> dict[str, Any]:
    return {
        "schema_version": "1.0",
        "project": "MYD WiFi Security Auditor",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "assessment_type": "passive_advertisement_analysis",
        "networks_count": len(networks),
        "networks": [network.to_dict() for network in networks],
        "limitations_fa": [
            "اطلاعات امنیتی از capabilities اعلام‌شده در نتیجه اسکن استخراج شده‌اند.",
            "این اطلاعات وضعیت مذاکره‌شده اتصال یا آسیب‌پذیری قطعی را اثبات نمی‌کنند.",
            "نشانگر WPS به‌تنهایی اثبات آسیب‌پذیری WPS نیست.",
            "اسکن غیرفعال انجام شده و هیچ تلاش احراز هویت یا اتصال صورت نگرفته است.",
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
