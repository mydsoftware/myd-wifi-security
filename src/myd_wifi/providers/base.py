"""قرارداد مشترک Providerهای سیستم‌عامل."""

from typing import Protocol

from ..connection import ConnectionInfo
from ..models import Network


class WiFiProvider(Protocol):
    """رابط حداقلی برای عملیات فقط‌خواندنی Wi-Fi."""

    name: str

    def scan_networks(self, timeout: int = 30) -> list[Network]:
        """شبکه‌های قابل مشاهده را بدون تلاش اتصال دریافت می‌کند."""
        ...

    def get_connection_info(self, timeout: int = 15) -> ConnectionInfo:
        """اطلاعات اتصال فعلی همین دستگاه را دریافت می‌کند."""
        ...
