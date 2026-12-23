"""Conservative analysis of advertised Wi-Fi capabilities."""

from .models import Finding, Network


def analyze_network(network: Network) -> Network:
    caps = network.capabilities.upper()
    tokens: list[str] = []

    # Parse advertised security markers. These are scan-result evidence,
    # not proof of the negotiated security of a client connection.
    if "SAE" in caps or "WPA3" in caps:
        tokens.append("WPA3")
    if "WPA2" in caps or "RSN" in caps:
        tokens.append("WPA2")
    if "WPA-" in caps and "WPA2" not in caps and "RSN" not in caps:
        tokens.append("WPA")
    if "OWE" in caps:
        tokens.append("OWE")
    if "WEP" in caps:
        tokens.append("WEP")
    if "TKIP" in caps:
        tokens.append("TKIP")
    if "CCMP" in caps or "GCMP" in caps:
        tokens.append("AES_FAMILY")
    if "WPS" in caps:
        tokens.append("WPS_ADVERTISED")
    if not any(x in caps for x in ("WPA", "RSN", "WEP", "OWE")):
        tokens.append("NO_SECURITY_MARKER")

    network.security = tokens
    findings: list[Finding] = []

    if "WEP" in tokens:
        findings.append(Finding(
            code="LEGACY_WEP_ADVERTISED",
            severity="high",
            title_fa="اعلام پشتیبانی از WEP",
            evidence="رشته capabilities شامل WEP است.",
            confidence="medium",
            recommendation_fa="WEP را غیرفعال و WPA2-AES یا WPA3 را فعال کنید.",
        ))

    if "WPA" in tokens:
        findings.append(Finding(
            code="LEGACY_WPA_ADVERTISED",
            severity="medium",
            title_fa="اعلام پشتیبانی از WPA قدیمی",
            evidence="رشته capabilities نشانگر WPA قدیمی دارد.",
            confidence="medium",
            recommendation_fa="در صورت سازگاری تجهیزات، WPA قدیمی را غیرفعال کنید.",
        ))

    if "TKIP" in tokens:
        findings.append(Finding(
            code="TKIP_ADVERTISED",
            severity="review",
            title_fa="اعلام پشتیبانی از TKIP",
            evidence="رشته capabilities شامل TKIP است؛ استفاده واقعی در اتصال اثبات نشده است.",
            confidence="limited",
            recommendation_fa="تنظیمات روتر را بررسی و در صورت امکان فقط AES/CCMP را مجاز کنید.",
        ))

    if "WPS_ADVERTISED" in tokens:
        findings.append(Finding(
            code="WPS_ADVERTISED",
            severity="review",
            title_fa="نشانگر WPS مشاهده شد",
            evidence="اسکنر عبارت WPS را در capabilities گزارش کرده است.",
            confidence="limited",
            recommendation_fa="وضعیت WPS را در پنل مدیریتی روتر بررسی و در صورت عدم نیاز غیرفعال کنید.",
        ))

    if "NO_SECURITY_MARKER" in tokens:
        findings.append(Finding(
            code="NO_SECURITY_MARKER",
            severity="review",
            title_fa="نشانگر رمزنگاری در خروجی مشاهده نشد",
            evidence="در capabilities نشانگر شناخته‌شده WPA/RSN/WEP/OWE پیدا نشد.",
            confidence="limited",
            recommendation_fa="نوع امنیت شبکه را از پنل روتر یا با بررسی مجاز تأیید کنید؛ این نتیجه به‌تنهایی اثبات شبکه باز نیست.",
        ))

    network.findings = findings
    return network
