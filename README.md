# Vacancy Alert Bot

Telegram-бот ищет вакансии по запросу `Python` на портале «Работа России» и отправляет их в один заданный чат. В карточке есть название вакансии, компания, зарплата и ссылка на публикацию.

## Как работает бот

- При запуске бот запрашивает первую страницу результатов (до 20 вакансий). Следующая проверка начинается через час после завершения предыдущей. Вакансии за пределами первой страницы могут остаться незамеченными.
- Бот пропускает записи без названия компании или ссылки. Уникальный индекс по `source_id` в PostgreSQL защищает от повторного сохранения вакансии.
- Для рассылки бот выбирает все записи с `sent = false`. После успешного ответа Telegram он отмечает каждую вакансию как отправленную. При ошибке Telegram бот повторит попытку в следующем цикле, даже если вакансия исчезнет из выдачи.

При первом запуске с пустой базой в чат могут прийти сразу 20 сообщений. Поисковый запрос и интервал проверки заданы в [app/main.py](app/main.py).

## Установка

Понадобятся Python 3.12 или новее, Git и запущенный PostgreSQL. Команды для Windows приведены для PowerShell.

### 1. Скачайте проект

```powershell
git clone https://github.com/Ibrahimm77/vacancy-alert-bot.git
cd vacancy-alert-bot
```

### 2. Создайте виртуальное окружение и установите зависимости

Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Linux и macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

### 3. Настройте Telegram и PostgreSQL

Создайте бота через [@BotFather](https://t.me/BotFather) и отправьте своему боту команду `/start` в личном чате. Создайте базу PostgreSQL, например `vacancy_alert_bot`, и заполните файл `.env` в корне проекта.

| Переменная | Значение |
| --- | --- |
| `BOT_TOKEN` | Токен, который выдал BotFather |
| `CHAT_ID` | Числовой ID чата для уведомлений. Для личного чата его можно найти в поле `message.chat.id` ответа метода Telegram Bot API `getUpdates` после отправки `/start` |
| `DB_URL` | Адрес базы в формате `postgresql+asyncpg://user:password@localhost:5432/vacancy_alert_bot` |

### 4. Создайте таблицы и запустите бота

Из корня проекта с активным виртуальным окружением выполните:

```powershell
python -m alembic upgrade head
python -m app.main
```

В терминале появится сообщение «Проверяю новые вакансии…», затем количество новых записей. Оставьте процесс запущенным для регулярных проверок. Для остановки нажмите `Ctrl+C`.

## Устройство проекта

| Файл | Назначение |
| --- | --- |
| [app/main.py](app/main.py) | Цикл проверки и повторная отправка уведомлений |
| [app/parser.py](app/parser.py) | Запросы к API через HTTPX, проверка и сохранение вакансий |
| [app/bot.py](app/bot.py) | Форматирование и отправка карточек через aiogram |
| [app/models.py](app/models.py) | Модель вакансии SQLAlchemy |
| [app/database.py](app/database.py) | Асинхронные сессии SQLAlchemy и подключение через asyncpg |
| [app/config.py](app/config.py) | Загрузка настроек через Pydantic Settings |
| [alembic/versions](alembic/versions) | История миграций PostgreSQL |
