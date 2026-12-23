# MYD WiFi Native Bridge

برنامه همراه Android برای خواندن نوع امنیت اتصال Wi-Fi جاری از API رسمی
`WifiInfo.getCurrentSecurityType()` و خروجی JSON برای هسته Python/Termux.

## سازگاری

- حداقل Android 12 / API 31
- هدف ساخت Android API 36
- بدون Root
- فقط خواندن اتصال فعال؛ بدون اسکن تهاجمی، اتصال یا تغییر تنظیمات

## ساخت APK

با JDK 17، Android SDK 36 و Gradle 8.11.1:

```bash
gradle -p android-native :app:assembleDebug
```

خروجی:
`android-native/app/build/outputs/apk/debug/app-debug.apk`

## استفاده روی گوشی

1. APK را نصب و برنامه MYD WiFi Native Bridge را باز کنید.
2. مجوزهای Nearby Wi-Fi و Location را بدهید؛ برای تطبیق دقیق، BSSID لازم است.
3. گوشی باید به شبکه Wi-Fi موردنظر متصل باشد.
4. روی «خواندن و ذخیره اطلاعات اتصال» بزنید.
5. فایل در `Download/MYD-WiFi/current-connection.json` ذخیره می‌شود.
6. در Termux، دسترسی Storage را قبلاً با `termux-setup-storage` فعال کرده باشید.
7. سپس فرمان `myd-wifi connection` یا `myd-wifi audit-current` را اجرا کنید.

فایل فقط تا ۵ دقیقه معتبر است و BSSID آن باید دقیقاً با BSSID گزارش Termux برابر باشد.
داده قدیمی یا متعلق به BSSID دیگر هرگز برای پرکردن negotiated_security پذیرفته نمی‌شود.

## نگاشت امنیت

مقادیر دقیق API حفظ می‌شوند. برای نمونه `SAE` به WPA3-Personal اشاره دارد؛
اما `PSK` به‌تنهایی بین WPA و WPA2 تمایز نمی‌گذارد و به‌صورت PSK گزارش می‌شود.
`UNKNOWN` به‌عنوان نوع امنیت معتبر پذیرفته نمی‌شود.
