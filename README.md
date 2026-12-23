# MYD WiFi Security Auditor

ابزار چندسکویی و متن‌باز برای شناسایی غیرفعال شبکه‌های Wi-Fi، تحلیل شواهد امنیتی قابل مشاهده و تولید گزارش فارسی. هسته تحلیل، مدل داده، CLI و قالب گزارش در Windows و Android/Termux مشترک است و دسترسی سیستم‌عامل از طریق Provider مستقل انجام می‌شود.

> وضعیت: نسخه آغازین توسعه (0.1.0). اسکن فقط‌خواندنی است؛ فرمان اتصال فقط اطلاعات اتصال فعلی همین دستگاه را می‌خواند.

## قابلیت‌ها

- اسکن غیرفعال شبکه‌های قابل مشاهده در Windows و Android/Termux
- نمایش SSID، BSSID، کانال و اطلاعات سیگنال در صورت ارائه سیستم‌عامل
- تحلیل محافظه‌کارانه WPA/WPA2/WPA3، cipherها و نشانگر WPS
- تفکیک قابلیت‌های اعلام‌شده از اطلاعات اتصال فعلی
- خواندن نوع امنیت مذاکره‌شده از Windows یا Android Native Bridge
- تطبیق اتصال فعلی با اسکن غیرفعال فقط بر اساس BSSID دقیق
- گزارش JSON محلی با قرارداد داده مشترک
- تست خودکار روی Windows و Ubuntu با Python 3.11 تا 3.14

## معماری

- **Core مشترک:** مدل‌ها، Analyzer، گزارش‌گیری، CLI و قرارداد JSON.
- **Windows Provider:** استفاده فقط‌خواندنی از `netsh wlan` و PowerShell.
- **Android/Termux Provider:** اسکن و اطلاعات اتصال از Termux:API.
- **Android Native Bridge:** برنامه Kotlin مستقل برای خواندن `WifiInfo.getCurrentSecurityType()`.
- **Native bridge validation:** پذیرش فقط داده تازه (حداکثر ۵ دقیقه) با BSSID دقیقاً برابر اتصال Termux.

## نصب روی Windows

پیش‌نیازها: Windows 10/11 و Python 3.11 یا جدیدتر.

```powershell
git clone https://github.com/mydsoftware/myd-wifi-security.git
cd myd-wifi-security
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

## نصب روی Android/Termux

Termux و برنامه همراه Termux:API را از منبع سازگار نصب کنید:

```bash
pkg update && pkg upgrade -y
pkg install python termux-api git -y
termux-setup-storage
git clone https://github.com/mydsoftware/myd-wifi-security.git
cd myd-wifi-security
python -m pip install -e ".[dev]" -i https://mirror-pypi.runflare.com/simple
```

## Android Native Bridge

برای دریافت نوع امنیت مذاکره‌شده، برنامه همراه Android را نیز بسازید و نصب کنید:

- سورس: [android-native](android-native/)
- دستور ساخت با JDK 17، Android SDK 36 و Gradle 8.11.1:

```bash
gradle -p android-native :app:assembleDebug
```

APK خروجی:
`android-native/app/build/outputs/apk/debug/app-debug.apk`

روی گوشی:
1. برنامه MYD WiFi Native Bridge را باز کنید.
2. مجوزهای Nearby Wi-Fi و Location را بدهید.
3. به Wi-Fi موردنظر متصل باشید.
4. گزینه «خواندن و ذخیره اطلاعات اتصال» را بزنید.
5. فایل در `Download/MYD-WiFi/current-connection.json` ذخیره می‌شود.
6. در Termux، پس از `termux-setup-storage`، اجرا کنید:

```bash
myd-wifi connection
myd-wifi audit-current --json reports/current-audit.json
```

فایل Native فقط ۵ دقیقه معتبر است؛ BSSID آن باید با BSSID خوانده‌شده توسط Termux دقیقاً برابر باشد. فایل قدیمی یا متعلق به شبکه دیگر رد می‌شود.

## فرمان‌ها

```bash
myd-wifi scan
myd-wifi scan --json reports/scan.json
myd-wifi analyze reports/scan.json
myd-wifi connection
myd-wifi connection --json reports/current-connection.json
myd-wifi audit-current
myd-wifi audit-current --json reports/current-audit.json
```

## شواهد امنیتی و محدودیت‌ها

- `advertised_security` فقط قابلیت‌های اعلام‌شده در Beacon/Scan را نشان می‌دهد.
- `negotiated_security` فقط از اطلاعات اتصال جاری و Provider معتبر ثبت می‌شود.
- Android Native Bridge از API رسمی `WifiInfo.getCurrentSecurityType()` استفاده می‌کند.
- مقدار `PSK` به‌تنهایی بین WPA و WPA2 تمایز نمی‌گذارد؛ ابزار آن را به WPA2 تبدیل نمی‌کند.
- مقدار `SAE` نشان‌دهنده WPA3-Personal است.
- WPS و TKIP در capabilities به‌تنهایی اثبات آسیب‌پذیری یا استفاده در اتصال جاری نیستند.
- در نبود مجوز BSSID، داده قدیمی یا mismatch، Native Bridge پذیرفته نمی‌شود.
- اطلاعات گزارش ممکن است شامل SSID، BSSID و IP باشد؛ پیش از انتشار ناشناس‌سازی کنید.

## محدوده

نسخه فعلی اسکن غیرفعال و تشخیص اتصال را انجام می‌دهد. آزمون فعال فقط در محدوده دارای مجوز صریح قابل افزودن است. پروژه شامل شکستن رمز، brute-force، دور زدن احراز هویت، deauthentication یا مختل‌سازی کاربران نیست.

## توسعه و تست

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
python -m compileall -q src
python -m json.tool schemas/report.schema.json
```

GitHub Actions تست Python را روی Windows و Ubuntu و Python 3.11 تا 3.14 و ساخت Android APK را جداگانه اجرا می‌کند.

## مجوز

MIT — فایل LICENSE را ببینید.
