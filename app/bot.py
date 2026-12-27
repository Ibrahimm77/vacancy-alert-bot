from html import escape

from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from app.config import settings
from app.models import Vacancy

bot = Bot(
    token=settings.BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML),
)


async def send_vacancy(vacancy: Vacancy) -> None:
    text = (
        f"🔥 <b>{escape(vacancy.title)}</b>\n"
        f"🏢 Компания: {escape(vacancy.company)}\n"
        f"💰 Зарплата: {escape(vacancy.salary or 'Не указана')}\n"
        f"🔗 <a href='{escape(vacancy.url)}'>Открыть вакансию</a>"
    )
    await bot.send_message(chat_id=settings.CHAT_ID, text=text)
