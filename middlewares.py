"""
Middleware مزدوج: (1) يمنع المستخدمين المحظورين، (2) يفرض الاشتراك بالقنوات
المطلوبة قبل تنفيذ أي أمر.
"""
import json
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from database import db


def get_required_channels() -> list[str]:
    raw = db.get_setting("required_channels", "[]")
    try:
        return json.loads(raw)
    except Exception:
        return []


def set_required_channels(channels: list[str]):
    db.set_setting("required_channels", json.dumps(channels))


class BanCheckMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = data.get("event_from_user")
        if user and db.is_banned(user.id):
            if isinstance(event, Message):
                await event.answer("🚫 تم حظرك من استخدام هذا البوت بسبب مخالفات متكررة.")
            elif isinstance(event, CallbackQuery):
                await event.answer("🚫 أنت محظور من استخدام هذا البوت.", show_alert=True)
            return
        return await handler(event, data)


class ForceSubscriptionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        channels = get_required_channels()
        if not channels:
            return await handler(event, data)

        user = data.get("event_from_user")
        bot = data.get("bot")
        if not user or not bot:
            return await handler(event, data)

        # الأدمن يتجاوز فحص الاشتراك دائماً
        from config import settings
        if user.id == settings.admin_id:
            return await handler(event, data)

        not_subscribed = []
        for channel in channels:
            try:
                member = await bot.get_chat_member(chat_id=channel, user_id=user.id)
                if member.status in ("left", "kicked"):
                    not_subscribed.append(channel)
            except Exception:
                # لو فشل الفحص (مثلاً البوت ليس أدمن بالقناة) نتجاهل هذه القناة بدل حظر الجميع
                continue

        if not_subscribed:
            markup = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=f"📢 اشترك في {ch}", url=f"https://t.me/{ch.lstrip('@')}")]
                for ch in not_subscribed
            ] + [[InlineKeyboardButton(text="✅ تحقق من الاشتراك", callback_data="check_subscription")]])

            text = "⚠️ يجب الاشتراك في القنوات التالية أولاً لاستخدام البوت:"
            if isinstance(event, Message):
                await event.answer(text, reply_markup=markup)
            elif isinstance(event, CallbackQuery):
                await event.answer()
                await event.message.answer(text, reply_markup=markup)
            return

        return await handler(event, data)
