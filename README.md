# MYD WiFi Security Auditor

ابزار متن‌باز و Android-first برای شناسایی شبکه‌های Wi-Fi، تحلیل شواهد امنیتی قابل مشاهده و تولید گزارش فارسی؛ با تمرکز بر اجرای محلی روی Termux و گوشی‌های ARM64.

> وضعیت: نسخه آغازین توسعه (0.1.0). اسکن شبکه‌های اطراف غیرفعال است؛ فرمان اتصال فقط اطلاعات اتصال فعلی همین دستگاه را می‌خواند.

## قابلیت‌ها

- شناسایی شبکه‌های قابل مشاهده با `Termux:API`
- نمایش SSID، BSSID، فرکانس، کانال، RSSI و قابلیت‌های اعلام‌شده
- تحلیل محافظه‌کارانه WPA/WPA2/WPA3، cipherها و نشانگر WPS
- تفکیک قابلیت‌های اعلام‌شده از اطلاعات اتصال فعلی
- گزارش JSON محلی
- تست خودکار روی Python 3.11 تا 3.14

## پلتفرم هدف

- Samsung Galaxy A54 / Android 16 / ARM64
- Termux و Python 3.14
- بدون نیاز اجباری به Root

Android ممکن است دسترسی مستقیم برنامه‌های عادی به Netlink و Monitor Mode را مسدود کند. اسکن شبکه‌ها از Android Wi-Fi API از طریق Termux:API انجام می‌شود.

## نصب روی Termux

Termux و برنامه همراه Termux:API را از منبع سازگار و یکسان نصب کنید:

```bash
pkg update && pkg upgrade -y
pkg install python termux-api git -y
termux-setup-storage
```

مجوزهای لازم Android برای Termux:API، از جمله Nearby devices/Wi-Fi و در نسخه‌های مربوط Location، باید فعال باشند.

## نصب پروژه

```bash
git clone https://github.com/mydsoftware/myd-wifi-security.git
cd myd-wifi-security
python -m pip install -e .
```

در صورت استفاده از mirror پایتون:

```bash
python -m pip install -e ".[dev]" -i https://mirror-pypi.runflare.com/simple
```

## فرمان‌ها

اسکن غیرفعال شبکه‌های قابل مشاهده:

```bash
myd-wifi scan
myd-wifi scan --json reports/scan.json
myd-wifi analyze reports/scan.json
```

خواندن اطلاعات اتصال Wi-Fi فعلی همین گوشی:

```bash
myd-wifi connection
myd-wifi connection --json reports/current-connection.json
```

فرمان `connection` از `termux-wifi-connectioninfo` استفاده می‌کند و SSID، BSSID، IP، فرکانس، سرعت لینک، Network ID و supplicant state را در صورت ارائه Android نمایش می‌دهد.

### محدودیت امنیت مذاکره‌شده

خروجی فعلی Termux:API نوع cipher یا پروتکل امنیتی مذاکره‌شده اتصال را ارائه نمی‌کند. بنابراین حتی اگر `supplicant_state=COMPLETED` باشد، مقدار `negotiated_security` عمداً `null` باقی می‌ماند. COMPLETED فقط وضعیت اتصال را نشان می‌دهد و مدرک WPA2/WPA3 یا AES/CCMP نیست.

برای اسکن شبکه‌های اطراف نیز `advertised_security` فقط از capabilities خوانده می‌شود و نباید با امنیت مذاکره‌شده اتصال اشتباه گرفته شود.

## تفسیر نتایج

- WPS در capabilities اثبات آسیب‌پذیری WPS نیست.
- TKIP یعنی پشتیبانی اعلام‌شده؛ نه لزوماً استفاده در اتصال جاری.
- نبود نشانگر امنیتی به‌تنهایی اثبات شبکه باز نیست.
- داده‌های اسکن و گزارش اتصال ممکن است شامل شناسه‌های حساس محلی باشند؛ قبل از اشتراک‌گذاری، SSID، BSSID و IP را حذف یا ناشناس‌سازی کنید.

## محدوده

نسخه پایه اسکن غیرفعال و خواندن اطلاعات اتصال دستگاه را انجام می‌دهد. آزمون فعال فقط در محدوده دارای مجوز صریح قابل افزودن است. پروژه شامل شکستن رمز، brute-force، دور زدن احراز هویت، deauthentication یا مختل‌سازی کاربران نیست.

## توسعه و تست

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
python -m compileall -q src
```

## مجوز

MIT — فایل LICENSE را ببینید.
