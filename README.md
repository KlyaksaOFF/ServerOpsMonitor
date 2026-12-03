# ServerOpsMonitor

[![CI](https://github.com/KlyaksaOFF/ServerOpsMonitor/actions/workflows/workflow.yml/badge.svg)](https://github.com/KlyaksaOFF/ServerOpsMonitor/actions/workflows/workflow.yml)

Monitor Linux servers from Telegram or a FastAPI web interface.

Мониторинг Linux-серверов через Telegram и веб-интерфейс FastAPI.

**English** · [Русский](#русский)

## English

### Features

| Where | What you can do |
| --- | --- |
| Telegram bot | Add and remove servers, run checks, refresh APT package indexes with `apt update`, and enable automatic checks. The bot sends results to Telegram every six hours for servers with automatic checks enabled. |
| Web interface | Sign in with Telegram, manage saved servers, run checks, use the SSH terminal, look up IPv4 addresses with IPinfo, and inspect a URL’s HTTP status, headers, and encoding. |
| Admin panel | View user and server counts, manage the administrator list, and delete server records by IP address. |

Ansible Runner checks SSH connectivity with the Ansible `ping` module and runs `uptime` on the remote host. The bot and web interface share a PostgreSQL database. Saved SSH passwords are encrypted with Fernet.

### Quick start

You’ll need Python 3.13 or later, `uv`, a running PostgreSQL instance with an empty database or an existing project database, and a bot token from [@BotFather](https://t.me/BotFather). To check a server, the machine running ServerOpsMonitor must be able to reach it over SSH using the supplied username and password.

```bash
git clone https://github.com/KlyaksaOFF/ServerOpsMonitor.git
cd ServerOpsMonitor
uv sync
cp .env.example .env
```

Generate a Fernet key and copy it into `.env` as `ENCRYPTION_KEY`.

```bash
uv run make key
```

Replace the placeholder values in [`.env.example`](.env.example) with your own settings in `.env`.

| Variable | Value |
| --- | --- |
| `BOT_TOKEN` | Bot token from BotFather. The API also uses it to verify Telegram sign-in data. |
| `BOT_LOGIN` | Telegram bot username used by the web sign-in widget and bot tests. |
| `DATABASE_URL` | SQLAlchemy connection string, for example `postgresql+asyncpg://user:password@localhost:5432/serverops`. |
| `ADMIN_ID` | Numeric Telegram user ID of the initial administrator. |
| `ENCRYPTION_KEY` | Fernet key. Keep it with your database backup so saved passwords remain readable after a restore. |
| `HOST`, `PORT` | API bind address and port. Use `127.0.0.1` and `8000` for local development. |
| `IPINFO_TOKEN` | IPinfo token for IPv4 lookups. |
| `API_ID`, `API_HASH`, `STRING_SESSION` | Telegram API credentials and an authorized Telethon session for the bot integration tests. |

Start the bot and API in separate terminals from the repository root. Start the second process after the first has initialized the database. Startup creates the tables and registers the administrator from `ADMIN_ID`.

```bash
# Telegram bot
uv run python -m bot.bot_main
```

```bash
# FastAPI
uv run python -m api.api_main
```

In Telegram, send `/start`, then `/servers`. Choose **Add server** and enter the SSH username, IPv4 address, and password. Open **List connected servers** to run a check or change automatic monitoring.

With the local settings above, the web interface is at `http://127.0.0.1:8000/` and FastAPI’s interactive documentation is at `http://127.0.0.1:8000/docs`. The Telegram sign-in widget requires the website domain configured for your bot in BotFather. Both processes show application diagnostics at the `DEBUG` level.

### Development

| Command | Purpose |
| --- | --- |
| `make lint` | Run Ruff. |
| `make test-api` | Run FastAPI page smoke tests. Set the application environment variables before collecting tests. |
| `make test-bot` | Run integration tests against a running bot with an authorized Telethon test account. The add-server test currently expects the IP prompt first, while the bot now asks for an SSH username first. |

[Docker Compose](docker-compose.yml) defines services for the bot, API, and PostgreSQL. The current setup needs additional configuration: pass the required environment variables to the application containers, supply or remove the `init.sql` bind mount, and adjust the API command because it calls `sudo`, which the [Dockerfile](Dockerfile) does not install.

## Русский

[English](#english)

### Возможности

| Где | Что можно сделать |
| --- | --- |
| Telegram-бот | Добавлять и удалять серверы, запускать проверки, обновлять индексы пакетов через `apt update` и включать автоматические проверки. Для серверов с автопроверкой бот отправляет результаты в Telegram раз в шесть часов. |
| Веб-интерфейс | Входить через Telegram, управлять сохранёнными серверами, запускать проверки, работать с SSH-терминалом, получать информацию об IPv4 через IPinfo и смотреть HTTP-статус, заголовки и кодировку ответа по URL. |
| Панель администратора | Смотреть количество пользователей и серверов, управлять списком администраторов и удалять записи о серверах по IP-адресу. |

Ansible Runner проверяет подключение по SSH модулем Ansible `ping` и запускает `uptime` на удалённом сервере. Бот и веб-интерфейс используют общую базу PostgreSQL. Сохранённые пароли SSH шифруются с помощью Fernet.

### Быстрый запуск

Понадобятся Python 3.13 или новее, `uv`, запущенный PostgreSQL с пустой базой или существующей базой проекта и токен бота от [@BotFather](https://t.me/BotFather). Для проверок машине, на которой работает ServerOpsMonitor, нужен доступ к серверам по SSH с указанным именем пользователя и паролем.

```bash
git clone https://github.com/KlyaksaOFF/ServerOpsMonitor.git
cd ServerOpsMonitor
uv sync
cp .env.example .env
```

Сгенерируйте ключ Fernet и сохраните его в `.env` как `ENCRYPTION_KEY`.

```bash
uv run make key
```

Заполните `.env` своими значениями по шаблону [`.env.example`](.env.example).

| Переменная | Значение |
| --- | --- |
| `BOT_TOKEN` | Токен бота от BotFather. API также использует его для проверки данных входа через Telegram. |
| `BOT_LOGIN` | Имя пользователя бота для виджета входа на сайте и тестов бота. |
| `DATABASE_URL` | Строка подключения SQLAlchemy, например `postgresql+asyncpg://user:password@localhost:5432/serverops`. |
| `ADMIN_ID` | Числовой Telegram ID первого администратора. |
| `ENCRYPTION_KEY` | Ключ Fernet. Храните его вместе с резервной копией базы, чтобы восстановить доступ к сохранённым паролям. |
| `HOST`, `PORT` | Адрес и порт API. Для локальной разработки подойдут `127.0.0.1` и `8000`. |
| `IPINFO_TOKEN` | Токен IPinfo для поиска сведений об IPv4. |
| `API_ID`, `API_HASH`, `STRING_SESSION` | Учётные данные Telegram API и авторизованная сессия Telethon для интеграционных тестов бота. |

Запустите бот и API из корня репозитория в отдельных терминалах. Запускайте второй процесс после того, как первый инициализирует базу. При запуске приложение создаёт таблицы и регистрирует администратора из `ADMIN_ID`.

```bash
# Telegram-бот
uv run python -m bot.bot_main
```

```bash
# FastAPI
uv run python -m api.api_main
```

В Telegram отправьте `/start`, затем `/servers`. Нажмите **Add server** и введите имя пользователя SSH, IPv4-адрес и пароль. В меню **List connected servers** можно запустить проверку или изменить настройки автопроверки.

С указанными локальными настройками веб-интерфейс доступен по адресу `http://127.0.0.1:8000/`, а интерактивная документация FastAPI — по адресу `http://127.0.0.1:8000/docs`. Для работы виджета входа привяжите домен сайта к боту в BotFather. Оба процесса выводят диагностические сообщения приложения на уровне `DEBUG`.

### Разработка

| Команда | Назначение |
| --- | --- |
| `make lint` | Запускает Ruff. |
| `make test-api` | Запускает базовые тесты страниц FastAPI. Перед запуском задайте переменные окружения приложения. |
| `make test-bot` | Запускает интеграционные тесты с работающим ботом и авторизованным тестовым аккаунтом Telethon. Тест добавления сервера пока ожидает первым запрос IP-адреса, а бот сначала запрашивает имя пользователя SSH. |

В [Docker Compose](docker-compose.yml) описаны сервисы бота, API и PostgreSQL. Для запуска текущей конфигурации нужно передать контейнерам приложения обязательные переменные окружения, добавить `init.sql` или убрать его монтирование и скорректировать команду запуска API. Она использует `sudo`, которого нет в образе из текущего [Dockerfile](Dockerfile).

## Repository layout / Структура проекта

```text
bot/                   Telegram polling, menus and handlers / запуск бота, меню и обработчики
api/routes/            FastAPI routes / маршруты FastAPI
api/templates/         Jinja2 web pages / веб-страницы Jinja2
services/              Ansible checks and SSH terminal / проверки Ansible и SSH-терминал
repositories/          Database queries / запросы к базе данных
db/                    SQLAlchemy models and setup / модели SQLAlchemy и подключение
utils/                 Validation, encryption and scheduled checks / валидация, шифрование и автопроверки
exceptions/            SSH exception types / классы исключений SSH
texts/                 Bot messages / тексты бота
api/tests_api/         FastAPI tests / тесты FastAPI
bot/tests_bot/         Telegram integration tests / интеграционные тесты Telegram
.github/workflows/     GitHub Actions
```
