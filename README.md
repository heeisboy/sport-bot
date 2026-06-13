# Sports News Summary Bot

Telegram-бот, который каждые 4 часа собирает спортивные новости из RSS-лент, делает саммари через Groq (бесплатно, Llama 3.3 70B) и отправляет в канал.

## Настройка

1. Создай бота через [@BotFather](https://t.me/BotFather) и получи токен
2. Добавь бота в канал как администратора
3. Скопируй `.env.example` в `.env` и заполни:

```bash
cp .env.example .env
```

```env
TELEGRAM_BOT_TOKEN=123456:ABC-DEF...
TELEGRAM_CHANNEL_ID=@my_sport_channel
GROQ_API_KEY=gsk_...
SUMMARY_INTERVAL_HOURS=4
```

## Запуск

### Docker (рекомендуется)

```bash
docker compose up -d
```

### Локально

```bash
pip install -r requirements.txt
python bot.py
```

## Структура

```
├── bot.py              # Точка входа, команды, планировщик
├── config.py           # Конфигурация, RSS-ленты
├── news_fetcher.py     # Парсинг RSS
├── summarizer.py       # Llama саммари
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env
```

## Добавление новостей

Отредактируй `RSS_FEEDS` в `config.py` — словарь `{вид_спорта: [ссылки на RSS]}`.
