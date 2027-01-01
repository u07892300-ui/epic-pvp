# More Stars

Сервис для продажи **Telegram Stars** и цифровых подарков через **Telegram Mini App**.
Проект включает backend на FastAPI, фронтенд Mini App, интеграции с платежами, бонусами и админ-инструментами.

## О проекте
`more-stars` решает полный цикл покупки внутри Telegram:
- пользователь выбирает Stars или подарок;
- оплачивает удобным способом;
- заказ подтверждается автоматически;
- выполняется доставка (Fragment / Gift API) с ретраями;
- администратор получает аудит и отчёты.

## Ключевые возможности
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:60cdbeaa17e8b6d1db73b2e477b618ce7f6c09f7ac87f1b64223986f91b8d2f7 -->

- продажа `Stars` по публичной цене Fragment в TON с наценкой 15%;

<!-- /coderabbit-ai-generated:v1 -->
- продажа `Telegram Gifts` из управляемого каталога;
- оплаты: `Crypto Pay`, `Platega (SBP/Card)`, `TonConnect`;
- `Robokassa` присутствует в коде, но сейчас временно отключена (`503`);
- промокоды, резервирование и погашение после успешной оплаты;
- бонусные начисления и реферальная программа;
- админ-панель с OTP-авторизацией, аналитикой и управлением настройками;
- фоновые задачи: синхронизация неоплаченных/зависших заказов, ретраи подарков, daily report, мониторинг доступности Mini App.

## Архитектура
```text
Telegram Mini App (frontend/) 
        |
        v
FastAPI backend (backend/app)
  |- Public API      (/settings, /promo, /gifts, /profile, /raffle)
  |- Orders API      (/orders/*)
  |- Webhooks API    (/webhook/*)
  |- Admin API       (/admin/* + /admin/panel)
  |
  +--> MongoDB Atlas (orders/users/promos/bonuses/audit)
  +--> Payment providers (Crypto Pay / Platega / TonCenter)
  +--> Delivery providers (Fragment for Stars, Pyrofork for Gifts)
  +--> Telegram Bot notifications (users/admins)
```

## Структура репозитория
- `backend/` — серверное приложение FastAPI, модели, API, интеграции, фоновые процессы.
- `frontend/` — Telegram Mini App и статические страницы (`index.html`, `success.html`, `failure.html` и др.).
- `docker-compose.yml` — локальный запуск приложения с внешней MongoDB.
- `.env.example` — пример всех переменных окружения.

## Поддерживаемые платежные сценарии
1. `POST /orders/crypto`
Создаёт заказ, считает сумму в crypto и возвращает инвойс Crypto Pay.

2. `POST /orders/platega`
Создаёт заказ и возвращает `redirect` для оплаты через Platega.

3. `POST /orders/tonconnect`
Создаёт заказ с уникальной TON-суммой для последующего матчинга транзакции.

4. `POST /orders/stars`
Создаёт инвойс Telegram Stars (для сценариев оплаты в звёздах).

5. Подтверждение/синхронизация статуса
- вебхуки: `/webhook/crypto`, `/webhook/platega/{token}`, `/webhook/robokassa`;
- fallback-синхронизация фоновыми джобами, если вебхук задержался/не пришёл.

## Безопасность
- защита `orders/*` через `x-telegram-init-data` (или `x-api-key` для доверенного канала);
- rate limit на создание/обработку заказов (`RATE_LIMIT_PER_MIN`);
- проверка подписи вебхуков провайдеров;
- админ-доступ через OTP и cookie-сессию;
- сравнение ключей через constant-time функции.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:aa5c43ddcd4695365a9bd0fbdbaf304b3f89c6dd21757216fc15ade89617b48b -->

## Railway

[Railway deployment, environment variables, and Telegram owner/admin setup](docs/railway.md).

## Требования

<!-- /coderabbit-ai-generated:v1 -->
- Docker + Docker Compose (рекомендуемый путь);
- Python 3.11+ для запуска без контейнеров; MongoDB Atlas или набор реплик MongoDB для всех вариантов.

## Быстрый старт (Docker)
1. Подготовьте переменные:
```bash
cp .env.example .env
```

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a52911a311451d98d9ff04cc5abf0d5323fbb5d8671714966cea2cd0dbb5514b -->

2. Для запуска заполните `BOT_TOKEN`, `MONGODB_URI` и `TG_OWNER_ID`. База `more_stars` используется по умолчанию. Для локального доступа к Telegram Mini App дополнительно укажите публичный HTTPS `MINI_APP_URL`. Платежи и доставка требуют отдельной настройки: [optional configuration](docs/optional-env.md).


<!-- /coderabbit-ai-generated:v1 -->
3. Запустите сервисы:
```bash
docker compose up -d --build
```

4. Проверьте запуск:
- backend: `http://localhost:8000`
- admin panel: `http://localhost:8000/admin/panel`

## Локальный запуск без Docker
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Важно: backend требует MongoDB с поддержкой транзакций и настройки подключения в `.env`.

## Переменные окружения
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:366d9dc18229ca5e4a15430ac52044bec7a7858396542f19178a81bfb83d2185 -->

Три основные переменные приведены в `.env.example`; дополнительные описаны в [optional configuration](docs/optional-env.md).

<!-- /coderabbit-ai-generated:v1 -->

Критичные группы:
- Telegram/бот: `BOT_TOKEN`, `MINI_APP_URL`
- авторизация API: `API_AUTH_KEY`, `ALLOW_UNVERIFIED_INITDATA`
- БД: `MONGODB_URI`, `MONGODB_DB`.
- платежи: `CRYPTOBOT_TOKEN`, `PLATEGA_*`, `TONCONNECT_WALLET_ADDRESS`, `TONCENTER_*`
- бизнес-настройки: `REFERRAL_PERCENT`, `STAR_COST_USD_PER_100`, `STAR_COST_RATE_SOURCE`, `BONUS_MIN_STARS`
- админ/отчёты: `ADMIN_CHAT_ID`, `ADMIN_REPORT_TIME`, `ADMIN_OTP_*`
- доставка Gifts через MTProto: `PYROFORK_*`

## Основные API-группы
Public:
- `GET /settings/public`
- `GET /gifts`
- `GET /promo/validate`, `POST /promo/apply`
- `GET /profile/summary`
- `GET /raffle/summary`

Orders:
- `POST /orders/crypto`
- `POST /orders/platega`
- `POST /orders/tonconnect`
- `POST /orders/stars`
- `POST /orders/gift/recipient`
- `POST /orders/stars/confirm`
- `GET /orders/last`, `GET /orders/history`, `GET /orders/{order_id}`

Admin:
- `POST /admin/otp/request`, `POST /admin/otp/verify`
- `GET/POST /admin/settings`
- `POST /admin/promo/create`
- `POST /admin/bonus/*`
- `GET/POST /admin/gifts`
- `GET /admin/analytics*`, `GET /admin/audit*`
- `POST /admin/raffle/*`

## Администрирование
- web-интерфейс: `/admin/panel`
- поддерживаются настройки цен, баннера, промо-текста, параметров розыгрышей;
- есть массовая выдача бонусов и генерация бонус-claim ссылок;
- собирается операционный аудит по оплатам и доставке.

## Фоновые процессы при старте backend
На `startup` автоматически запускаются:
- инициализация/создание схемы БД;
- ежедневные отчёты администраторам;
- проверка доступности `MINI_APP_URL`;
- sync статусов платежей и догрузка зависших заказов;
- цикл ретрая неотправленных подарков;
- polling админ-бота.

## Тесты
```bash
cd backend
pytest
```

## Эксплуатационные заметки
- для Production рекомендуется проксировать backend через Nginx/Caddy;
- `frontend/` обычно разворачивается как статический сайт (домен из `MINI_APP_URL`);
- в проде обязательно задайте уникальные секреты и выключите `ALLOW_UNVERIFIED_INITDATA`;
- перед релизом проверьте webhook-секреты и allowlist IP для платежных провайдеров.

## Статус проекта
Репозиторий активный, сфокусирован на Telegram Mini App e-commerce сценариях (Stars + Gifts).
