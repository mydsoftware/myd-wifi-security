# تغییرات

## Unreleased

- افزودن فرمان `myd-wifi connection` برای خواندن اطلاعات اتصال فعلی همین دستگاه با Termux:API.
- افزودن گزارش JSON مستقل برای اتصال جاری با schema نسخه 1.2.
- اعلام صریح اینکه Termux:API در این مسیر نوع امنیت مذاکره‌شده را ارائه نمی‌کند.
- اصلاح metadata مجوز به SPDX string و رفع هشدار deprecation مربوط به license.
- افزودن تست‌های parser، CLI و گزارش اتصال.

## 0.1.0

- اسکن غیرفعال شبکه‌های قابل مشاهده از طریق Termux:API.
- تحلیل محافظه‌کارانه capabilities و تولید Finding.
- تفکیک advertised_security از negotiated_security.
- خروجی JSON و رابط خط فرمان.
