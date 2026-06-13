import asyncio
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.constants import ParseMode
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL_ID, SUMMARY_INTERVAL_HOURS
from news_fetcher import fetch_all_news
from summarizer import generate_full_summary

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

HELP_TEXT = """🏆 <b>Спортивный бот-саммари</b>

<b>Команды:</b>
/help — показать эту справку

<b>Как работает:</b>
Бот автоматически собирает новости из RSS-лент по 8 видам спорта и отправляет саммари в канал каждые {hours} часов.

<b>Виды спорта:</b>
⚽ Футбол · 🏒 Хоккей · 🏀 Баскетбол · 🎾 Теннис
🏎 Моторспорт · 🏉 Регби · ⛳ Гольф · 🥊 MMA/Бокс

<b>Источники:</b>
BBC Sport, Championat, ESPN

🤖 <i>Саммари генерируется AI (Llama 3.3 70B, Groq)</i>"""

scheduler = AsyncIOScheduler()
app: Application = None


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        HELP_TEXT.format(hours=SUMMARY_INTERVAL_HOURS),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )


async def send_summary():
    try:
        logger.info("Начинаю сбор новостей...")
        all_news = await fetch_all_news()

        total = sum(len(a) for a in all_news.values())
        logger.info(f"Собрано {total} новостей по {len(all_news)} видам спорта")

        if total == 0:
            logger.info("Нет новостей, пропускаю отправку")
            return

        messages = await generate_full_summary(all_news)

        for msg in messages:
            for attempt in range(3):
                try:
                    await app.bot.send_message(
                        chat_id=TELEGRAM_CHANNEL_ID,
                        text=msg,
                        parse_mode=ParseMode.HTML,
                        disable_web_page_preview=True,
                    )
                    break
                except Exception as e:
                    if attempt < 2:
                        logger.warning(f"Повтор отправки ({attempt+1}/3): {e}")
                        await asyncio.sleep(2)
                    else:
                        logger.error(f"Не удалось отправить: {e}")
        logger.info(f"Саммари отправлено ({len(messages)} сообщений)")

    except Exception as e:
        logger.error(f"Ошибка при отправке саммари: {e}", exc_info=True)


async def main():
    global app
    logger.info("Бот запускается...")

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("help", help_cmd))

    await app.initialize()
    await app.start()
    await app.updater.start_polling(allowed_updates=Update.ALL_TYPES)

    scheduler.add_job(
        send_summary,
        "interval",
        hours=SUMMARY_INTERVAL_HOURS,
        next_run_time=None,
    )
    scheduler.start()
    logger.info(f"Планировщик запущен: саммари каждые {SUMMARY_INTERVAL_HOURS}ч")

    asyncio.create_task(send_summary())

    logger.info("Бот работает. Нажми Ctrl+C для остановки.")
    try:
        while True:
            await asyncio.sleep(3600)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()
        await app.updater.stop()
        await app.stop()
        await app.shutdown()
        logger.info("Бот остановлен")


if __name__ == "__main__":
    asyncio.run(main())
