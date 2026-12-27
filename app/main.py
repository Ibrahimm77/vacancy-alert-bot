import asyncio
import logging

import httpx
from aiogram.exceptions import TelegramAPIError
from sqlalchemy import select

from app.database import async_session_maker
from app.models import Vacancy
from app.parser import fetch_vacancies, save_new_vacancies
from app.bot import bot, send_vacancy


async def check_vacancies() -> None:
    print("Проверяю новые вакансии...")

    try:
        items = await fetch_vacancies("Python")
    except httpx.HTTPError:
        logging.exception("Ошибка загрузки вакансий")
    else:
        new_vacancies = await save_new_vacancies(items)
        print(f"Найдено новых вакансий: {len(new_vacancies)}")

    async with async_session_maker() as session:
        query = select(Vacancy).where(Vacancy.sent.is_(False)).order_by(Vacancy.id)
        pending = list(await session.scalars(query))
        await session.commit()

        for vacancy in pending:
            try:
                await send_vacancy(vacancy)
            except TelegramAPIError:
                logging.exception("Ошибка отправки вакансии %s", vacancy.id)
            else:
                vacancy.sent = True
                await session.commit()
            await asyncio.sleep(0.5)


async def main() -> None:
    try:
        while True:
            await check_vacancies()
            await asyncio.sleep(3600)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
