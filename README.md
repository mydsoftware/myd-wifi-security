# MYD WiFi Security Auditor

ابزار چندسکویی و متن‌باز برای شناسایی غیرفعال شبکه‌های Wi-Fi، تحلیل شواهد امنیتی قابل مشاهده و تولید گزارش فارسی. هسته تحلیل، مدل داده، CLI و قالب گزارش در Windows و Android/Termux مشترک است و دسترسی سیستم‌عامل از طریق Provider مستقل انجام می‌شود.

> وضعیت: نسخه آغازین توسعه (0.1.0). اسکن فقط‌خواندنی است؛ فرمان اتصال فقط اطلاعات اتصال فعلی همین دستگاه را می‌خواند.

## قابلیت‌ها

- اسکن غیرفعال شبکه‌های قابل مشاهده در Windows و Android/Termux
- نمایش SSID، BSSID، کانال و اطلاعات سیگنال در صورت ارائه سیستم‌عامل
- تحلیل محافظه‌کارانه WPA/WPA2/WPA3، cipherها و نشانگر WPS
- تفکیک قابلیت‌های اعلام‌شده از اطلاعات اتصال فعلی
- خواندن اطلاعات اتصال فعلی و نوع امنیت مذاکره‌شده در صورت ارائه Provider
- تطبیق اتصال فعلی با اسکن غیرفعال فقط بر اساس BSSID دقیق و گزارش یکپارچه
- گزارش JSON محلی با قرارداد داده مشترک
- تست خودکار روی Windows و Ubuntu با Python 3.11 تا 3.14

## معماری

- **Core مشترک:** مدل‌ها، Analyzer، گزارش‌گیری، CLI و قرارداد JSON.
- **Windows Provider:** استفاده فقط‌خواندنی از `netsh wlan` و PowerShell `Get-NetIPAddress` برای IP رابط متصل.
- **Android/Termux Provider:** استفاده از Termux:API.
- **Android Native Provider:** در نقشه راه برای دسترسی رسمی‌تر به APIهای Android.
- **Provider انتخابی:** به‌صورت خودکار بر اساس سیستم‌عامل جاری انتخاب می‌شود.

## نصب روی Windows

پیش‌نیازها:
- Windows 10 یا 11
- Python 3.11 یا جدیدتر
- قابلیت WLAN و درایور Wi-Fi فعال
- اجرای فرمان‌های `netsh wlan` در سیستم

در PowerShell:

```powershell
git clone https://github.com/mydsoftware/myd-wifi-security.git
cd myd-wifi-security
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

اگر PowerShell اجرای فعال‌سازی را مسدود کرد، می‌توان فرمان‌ها را با مسیر مستقیم اجرا کرد:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\myd-wifi.exe scan
```

## نصب روی Android/Termux

Termux و برنامه همراه Termux:API را از منبع سازگار و یکسان نصب کنید:

```bash
pkg update && pkg upgrade -y
pkg install python termux-api git -y
termux-setup-storage
git clone https://github.com/mydsoftware/myd-wifi-security.git
cd myd-wifi-security
python -m pip install -e ".[dev]" -i https://mirror-pypi.runflare.com/simple
```

مجوزهای لازم Android برای Termux:API، از جمله Nearby devices/Wi-Fi و در نسخه‌های مربوط Location، باید فعال باشند.

## فرمان‌ها (مشترک)

اسکن غیرفعال شبکه‌های قابل مشاهده:

```bash
myd-wifi scan
myd-wifi scan --json reports/scan.json
myd-wifi analyze reports/scan.json
```

خواندن اطلاعات اتصال Wi-Fi فعلی همین دستگاه:

```bash
myd-wifi connection
myd-wifi connection --json reports/current-connection.json

# تطبیق اتصال فعلی با اسکن غیرفعال بر اساس BSSID دقیق
myd-wifi audit-current
myd-wifi audit-current --json reports/current-audit.json
```

نسخه:

```bash
myd-wifi --version
```

## قرارداد گزارش مشترک

ساختار گزارش‌های اسکن و اتصال در فایل `schemas/report.schema.json` تعریف شده است. این قرارداد برای هر دو Provider ویندوز و Android/Termux مشترک است.

## شواهد امنیتی و محدودیت‌ها

- `advertised_security` فقط قابلیت‌های اعلام‌شده در نتیجه اسکن را نشان می‌دهد.
- فرمان `audit-current` اتصال را فقط با برابری دقیق BSSID به نتیجه اسکن پیوند می‌دهد؛ در نبود یا تکرار BSSID، تطبیق ناموفق/مبهم گزارش می‌شود و SSID یا RSSI جایگزین آن نمی‌شوند.
- `negotiated_security` فقط وقتی مقدار می‌گیرد که Provider اطلاعات اتصال جاری را با شواهد کافی ارائه کند.
- در Termux:API فعلی، نوع رمزنگاری مذاکره‌شده از فرمان connectioninfo ارائه نمی‌شود؛ بنابراین مقدار آن `null` می‌ماند.
- در Windows، Authentication و Cipher خروجی رابط متصل از `netsh wlan show interfaces` در صورت وجود به‌عنوان اطلاعات اتصال جاری گزارش می‌شوند.
- WPS در capabilities اثبات آسیب‌پذیری WPS نیست.
- TKIP یعنی پشتیبانی اعلام‌شده؛ نه لزوماً استفاده در اتصال جاری.
- درصد Signal ویندوز معادل RSSI برحسب dBm نیست و در فیلد RSSI قرار نمی‌گیرد.
- نسخه فعلی Windows Provider خروجی انگلیسی و برخی برچسب‌های آلمانی `netsh` را تجزیه می‌کند؛ برای زبان‌ها یا قالب‌های ناشناخته باید Provider بومی توسعه یابد. داده ناقص به‌عنوان نتیجه قطعی تفسیر نمی‌شود.
- Android ممکن است دسترسی مستقیم برنامه‌های عادی به Netlink و Monitor Mode را مسدود کند؛ اسکن از Android Wi-Fi API از طریق Termux:API انجام می‌شود.
- اطلاعات اسکن و گزارش اتصال ممکن است شامل شناسه‌های حساس محلی باشند؛ قبل از اشتراک‌گذاری، SSID، BSSID و IP را حذف یا ناشناس‌سازی کنید.

## تفسیر نتایج

- نبود نشانگر امنیتی به‌تنهایی اثبات شبکه باز نیست.
- وضعیت اتصال به‌تنهایی نوع رمزنگاری را مشخص نمی‌کند.
- مقادیر `null` یعنی Provider داده را ارائه نکرده است؛ نه اینکه الزاماً مقدار متناظر وجود ندارد.

## محدوده

نسخه پایه اسکن غیرفعال و خواندن اطلاعات اتصال دستگاه را انجام می‌دهد. آزمون فعال فقط در محدوده دارای مجوز صریح قابل افزودن است. پروژه شامل شکستن رمز، brute-force، دور زدن احراز هویت، deauthentication یا مختل‌سازی کاربران نیست.

## توسعه و تست

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
python -m compileall -q src
```

GitHub Actions تست‌ها را روی Windows و Ubuntu و Python 3.11 تا 3.14 اجرا می‌کند.

## مجوز

MIT — فایل LICENSE را ببینید.
