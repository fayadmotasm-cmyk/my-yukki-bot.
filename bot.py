import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import settings
from database import db
from middlewares import BanCheckMiddleware, ForceSubscriptionMiddleware
from security import process_manager
import handlers.user as user_handlers
import handlers.admin as admin_handlers

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("hosting_bot")


async def main():
    bot = Bot(token=settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()

    db.init_db()

    dp.message.middleware(BanCheckMiddleware())
    dp.callback_query.middleware(BanCheckMiddleware())
    dp.message.middleware(ForceSubscriptionMiddleware())
    dp.callback_query.middleware(ForceSubscriptionMiddleware())

    dp.include_router(admin_handlers.router)
    dp.include_router(user_handlers.router)

    async def kill_notifier(bot_id: int, reason: str):
        row = db.get_bot(bot_id)
        if not row:
            return
        db.update_bot_status(bot_id, "stopped", None)
        try:
            await bot.send_message(row["user_id"], f"🛑 تم إيقاف بوتك {row['file_name']} تلقائياً.\nالسبب: {reason}")
            await bot.send_message(settings.admin_id, f"🛑 تم إيقاف بوت المستخدم {row['user_id']} تلقائياً.\nالسبب: {reason}")
        except Exception as e:
            logger.warning(f"فشل إرسال إشعار القتل التلقائي: {e}")

    monitor_task = asyncio.create_task(process_manager.monitor_loop(kill_notifier))

    try:
        await dp.start_polling(bot)
    finally:
        monitor_task.cancel()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
