import httpx
from sqlalchemy import select
from app.database import async_session_maker
from app.models import Vacancy


async def fetch_vacancies(search_text: str) -> list[dict]:
    # Запрашиваем одну страницу вакансий у API «Работы России».
    url = "https://opendata.trudvsem.ru/api/v1/vacancies"

    # httpx добавит параметры в адрес запроса, например ?text=Python&limit=20.
    params = {
        "text": search_text,
        "limit": 20,
    }
    # В заголовке User-Agent указываем название и версию приложения.
    headers = {"User-Agent": "Vacancy-Alert-Bot/1.0"}

    # Тайм-аут в 30 секунд действует на отдельные сетевые операции.
    # При выходе из async with клиент автоматически закроет соединения.
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Пока ждём ответ, asyncio может выполнять другие задачи.
        response = await client.get(url=url, params=params, headers=headers)
        # Если статус ответа вне диапазона 200–299, получим исключение HTTPStatusError.
        response.raise_for_status()
        data = response.json()

        # В ответе API список вакансий лежит внутри results.
        # Если нет ключа results, берём пустой словарь, а если нет vacancies — пустой список.
        return data.get("results", {}).get("vacancies", [])


async def save_new_vacancies(items: list[dict]) -> list[Vacancy]:
    # Собираем только те вакансии, которые добавим в базу в этом цикле.
    new_vacancies = []
    async with async_session_maker() as session:
        for item in items:
            # Каждый элемент ответа содержит отдельный словарь с полями вакансии.
            vac = item["vacancy"]

            # Без второго аргумента .get() возвращает None, если ключа нет.
            # Если компания отсутствует или пуста, первая проверка даст True.
            # Тогда Python пропустит остальные проверки после or, включая поиск имени.
            company = vac.get("company")
            if not company or not company.get("name") or not vac.get("vac_url"):
                print(f"Пропускаю вакансию {vac['id']} — нет ссылки или названия компании")
                # Переходим к следующей вакансии до запроса к базе.
                continue

            # Сверяем ID из API с колонкой source_id, чтобы не сохранять дубликаты.
            query = select(Vacancy).where(Vacancy.source_id == vac["id"])
            result = await session.execute(query)
            # Получаем объект Vacancy или None, если такой записи ещё нет.
            existing = result.scalar_one_or_none()

            if existing is None:
                # После проверки выше имя компании и ссылку можно читать через [].
                # Зарплата необязательна, поэтому для неё используем .get().
                vacancy = Vacancy(
                    source_id=vac["id"],
                    title=vac["job-name"],
                    company=company["name"],
                    salary=vac.get("salary"),
                    url=vac["vac_url"],
                )
                # SQLAlchemy может отправить INSERT уже перед следующим SELECT.
                # Изменения станут видны другим транзакциям после commit.
                session.add(vacancy)
                new_vacancies.append(vacancy)

        # Фиксируем все новые записи одной транзакцией после цикла.
        await session.commit()
        # В main.py по этому списку считаем новые вакансии.
        # Для рассылки бот отдельно выбирает все записи с sent=False.
        return new_vacancies
