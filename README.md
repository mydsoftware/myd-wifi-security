# MYD WiFi Security Auditor

ابزار متن‌باز و Android-first برای شناسایی شبکه‌های Wi-Fi، تحلیل شواهد امنیتی قابل مشاهده و تولید گزارش فارسی؛ با تمرکز بر اجرای محلی روی Termux و گوشی‌های ARM64.

> وضعیت: نسخه آغازین توسعه (0.1.0-dev). این نسخه فقط اسکن غیرفعال مبتنی بر Android/Termux API و تحلیل اطلاعات اعلام‌شده توسط Access Point را انجام می‌دهد.

## اهداف نسخه

- شناسایی شبکه‌های قابل مشاهده با `Termux:API`
- نمایش SSID، BSSID، فرکانس، کانال، RSSI و قابلیت‌های اعلام‌شده
- تحلیل محافظه‌کارانه WPA/WPA2/WPA3، cipherها و نشانگر WPS
- تفکیک صریح قابلیت‌های اعلام‌شده از امنیت مذاکره‌شده اتصال
- خروجی JSON محلی با زمان ثبت و محدودیت‌های تحلیل
- اجرای تست‌های خودکار روی Python

## وضعیت پلتفرم هدف

- دستگاه مرجع: Samsung Galaxy A54
- Android: 16
- معماری: aarch64 / ARM64
- Python: 3.14.11
- محیط: Termux، بدون نیاز اجباری به Root

Android ممکن است دسترسی مستقیم برنامه‌های عادی به Netlink، Generic Netlink و Monitor Mode را مسدود کند. پروژه برای اسکن عادی از Android Wi-Fi API از طریق Termux:API استفاده می‌کند و قابلیت‌های در دسترس را جعل نمی‌کند.

## نصب روی Termux

نصب Termux و برنامه همراه Termux:API از منبع سازگار و یکسان انجام شود. سپس:

```bash
pkg update && pkg upgrade -y
pkg install python termux-api git -y
termux-setup-storage
```

مجوزهای لازم Android برای Termux:API، از جمله Nearby devices/Wi-Fi و در نسخه‌های مربوط Location، باید فعال باشند. برای اسکن تازه ممکن است روشن بودن Location و Wi-Fi لازم باشد.

## اجرا از سورس

```bash
git clone https://github.com/mydsoftware/myd-wifi-security.git
cd myd-wifi-security
python -m pip install -e .
myd-wifi scan
```

بدون نصب:

```bash
PYTHONPATH=src python -m myd_wifi
```

## فرمان‌ها

```bash
myd-wifi scan
myd-wifi scan --json reports/scan.json
myd-wifi analyze reports/scan.json
```

اسکن شبکه‌های اطراف ممکن است تحت محدودیت نرخ اسکن Android باشد. ابزار در صورت نبود Termux:API یا رد شدن مجوز، خطای روشن و قابل تشخیص ارائه می‌کند.

## مدل شواهد امنیتی

نسخه 1.1 گزارش سه مفهوم را جدا نگه می‌دارد:

- `advertised_security`: پروتکل‌ها و cipherهایی که از capabilities نتیجه اسکن استخراج شده‌اند.
- `negotiated_security`: امنیت مذاکره‌شده برای یک اتصال مشخص؛ در اسکن غیرفعال شبکه‌های اطراف در دسترس نیست و مقدار آن `null` است.
- `security`: نام قدیمی فیلد `advertised_security` که برای سازگاری با مصرف‌کنندگان گزارش‌های نسخه 1.0 حفظ شده است.

در خروجی CLI نیز `Advertised` و `Negotiated` جداگانه نمایش داده می‌شوند. مقدار «نامشخص» برای Negotiated به معنی ناامن بودن شبکه نیست؛ فقط داده لازم برای تعیین آن در اختیار اسکن غیرفعال نیست.

## تفسیر نتایج

- وجود `WPS` در capabilities فقط نشانگر اعلام‌شده در Beacon/Scan Result است؛ اثبات آسیب‌پذیری WPS نیست.
- وجود `TKIP` نشان‌دهنده پشتیبانی اعلام‌شده است؛ لزوماً به معنی استفاده از TKIP در اتصال جاری نیست.
- تشخیص WPA2 یا WPA3 از capabilities به‌تنهایی وضعیت پیکربندی مؤثر یا آسیب‌پذیری را ثابت نمی‌کند.
- قدرت سیگنال، SSID و BSSID به‌تنهایی مبنای تشخیص حمله یا هویت مالک نیستند.
- داده‌های اسکن ممکن است شامل شناسه‌های شبکه‌های مجاور باشند؛ پیش از انتشار گزارش، اطلاعات حساس را حذف یا ناشناس‌سازی کنید.

## محدوده امنیتی

نسخه پایه برای شناسایی غیرفعال و تحلیل اطلاعات عمومی رادیویی طراحی شده است. آزمون فعال فقط باید در محدوده‌ای اجرا شود که مجوز صریح و قابل اثبات برای آن وجود دارد. این پروژه شامل شکستن رمز شبکه‌های دیگران، brute-force، دور زدن احراز هویت، deauthentication یا مختل‌سازی کاربران نیست. اتصال و آزمون ارتباطی در نسخه‌های بعدی صرفاً با اعتبارنامه‌ای که مجاز به استفاده از آن هستید و در محدوده ثبت‌شده اضافه خواهد شد.

## توسعه و تست

```bash
python -m pip install -e ".[dev]"
pytest -q
python -m compileall -q src
```

## ساختار

```text
src/myd_wifi/
  __init__.py
  __main__.py
  cli.py
  analyzer.py
  models.py
  reporting.py
  scanner.py
tests/
.github/workflows/ci.yml
```

## زبان

کد و شناسه‌های فنی به انگلیسی؛ مستندات و پیام‌های کاربری تا حد امکان فارسی هستند.

## مجوز

MIT — فایل LICENSE را ببینید.
