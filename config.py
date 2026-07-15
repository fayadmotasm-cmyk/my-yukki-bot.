"""
إعدادات البوت - لا تضع التوكن هنا مباشرة في بيئة الإنتاج، استخدم متغيرات البيئة (.env)
"""
import os
from dataclasses import dataclass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOADS_DIR = os.path.join(BASE_DIR, "uploaded_bots")
DB_PATH = os.path.join(BASE_DIR, "bot_data.db")

os.makedirs(UPLOADS_DIR, exist_ok=True)


@dataclass
class Settings:
    bot_token: str = os.getenv("HOST_BOT_TOKEN", "REPLACE_ME")
    admin_id: int = int(os.getenv("HOST_BOT_ADMIN_ID", "0"))
    owner_username: str = os.getenv("HOST_BOT_OWNER_USERNAME", "@your_username")

    # حدود الموارد الافتراضية لكل بوت مرفوع (قابلة للتعديل من الأدمن لاحقاً)
    max_ram_mb: int = 300           # الحد الأقصى للذاكرة بالميجابايت لكل عملية
    max_cpu_percent: float = 50.0   # الحد الأقصى لنسبة CPU المستمرة
    monitor_interval_sec: int = 5   # كل كم ثانية يتم فحص الموارد
    cpu_grace_checks: int = 3       # عدد الفحوصات المتتالية المتجاوزة قبل القتل (لتفادي false positives)

    # القنوات الإجبارية (Force Subscription) - يمكن تعديلها من لوحة التحكم وتُحفظ في settings بقاعدة البيانات
    default_required_channels: tuple = ()

    max_bots_default: int = 1
    max_bots_vip: int = 5
    max_strikes_before_ban: int = 3

    pip_install_timeout_sec: int = 300
    venv_creation_timeout_sec: int = 120


settings = Settings()
