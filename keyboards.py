from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import settings


def main_menu(user_id: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="📤 رفع ملف", callback_data="upload")
    b.button(text="🤖 بوتاتي", callback_data="my_bots")
    b.button(text="📞 تواصل مع المالك", url=f"https://t.me/{settings.owner_username.lstrip('@')}")
    if user_id == settings.admin_id:
        b.button(text="🛠️ لوحة تحكم الأدمن", callback_data="admin_panel")
    b.adjust(2, 1, 1)
    return b.as_markup()


def bot_list_keyboard(bots) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for bot in bots:
        icon = "🟢" if bot["status"] == "running" else "🔴"
        b.button(text=f"{icon} {bot['file_name']}", callback_data=f"botinfo_{bot['id']}")
    b.button(text="⬅️ رجوع", callback_data="back_main")
    b.adjust(1)
    return b.as_markup()


def bot_control_keyboard(bot_row) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    if bot_row["status"] == "running":
        b.button(text="⏹️ إيقاف", callback_data=f"stop_{bot_row['id']}")
    else:
        b.button(text="▶️ تشغيل", callback_data=f"start_{bot_row['id']}")
    b.button(text="🗑️ حذف", callback_data=f"delete_{bot_row['id']}")
    b.button(text="⏱️ التوقيت", callback_data=f"uptime_{bot_row['id']}")
    b.button(text="⬅️ رجوع", callback_data="my_bots")
    b.adjust(2, 1, 1)
    return b.as_markup()


def admin_panel_keyboard() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="👥 المستخدمون", callback_data="adm_users")
    b.button(text="⚙️ الإعدادات العامة", callback_data="adm_settings")
    b.button(text="📁 المرفوعات", callback_data="adm_uploads")
    b.button(text="📊 تقرير السيرفر", callback_data="adm_stats")
    b.button(text="📢 إذاعة", callback_data="adm_broadcast")
    b.button(text="💳 الاشتراكات", callback_data="adm_subs")
    b.button(text="⬅️ رجوع", callback_data="back_main")
    b.adjust(2, 2, 2, 1)
    return b.as_markup()


def confirm_keyboard(action: str, target_id) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="✅ تأكيد", callback_data=f"confirm_{action}_{target_id}")
    b.button(text="❌ إلغاء", callback_data="back_main")
    b.adjust(2)
    return b.as_markup()
