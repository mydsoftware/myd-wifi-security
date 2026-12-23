# تغییرات

## Unreleased

- افزودن فرمان `audit-current` برای تطبیق دقیق BSSID اتصال جاری با اسکن غیرفعال.
- افزودن گزارش JSON نسخه 1.3 با وضعیت تطبیق، شواهد advertised و negotiated مجزا و محدودیت‌های صریح.
- جلوگیری از انتخاب حدسی شبکه بر اساس SSID یا قدرت سیگنال؛ وضعیت‌های BSSID ناموجود، پیدا نشدن و تطبیق مبهم جداگانه گزارش می‌شوند.
- افزودن تست‌های تطبیق BSSID، عدم fallback به SSID، BSSID ناموجود/تکراری و جداسازی شواهد امنیتی.

- افزودن قرارداد `WiFiProvider` برای جداسازی هسته مشترک از سیستم‌عامل.
- افزودن Windows Provider مبتنی بر `netsh wlan` برای اسکن غیرفعال و اطلاعات اتصال جاری.
- دریافت IPv4 رابط Wi-Fi متصل در Windows از طریق PowerShell `Get-NetIPAddress`.
- پشتیبانی از برچسب‌های خروجی انگلیسی و آلمانی `netsh` و افزودن تست‌های parser محلی‌سازی‌شده.
- حفظ Termux Provider و APIهای سازگاری قبلی.
- انتخاب خودکار Provider بر اساس سیستم‌عامل.
- گسترش مدل ConnectionInfo برای ارائه provider، authentication، cipher، channel و signal percentage.
- افزودن تست parser خروجی Windows.
- افزودن فیلد مستقل `signal_percent` تا درصد سیگنال Windows با RSSI برحسب dBm اشتباه نشود.
- تعریف JSON Schema مشترک برای گزارش‌های اسکن نسخه 1.1 و اتصال نسخه 1.2.
- گسترش CI به Windows و Ubuntu با Python 3.11 تا 3.14.
- بازنویسی مستندات نصب و اجرای Windows و Android/Termux.

## 0.1.0

- اسکن غیرفعال شبکه‌های قابل مشاهده از طریق Termux:API.
- تحلیل محافظه‌کارانه capabilities و تولید Finding.
- تفکیک advertised_security از negotiated_security.
- خروجی JSON و رابط خط فرمان.
