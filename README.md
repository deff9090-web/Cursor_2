# Мониторинг конкурентов

Мультимодальный MVP-ассистент для анализа конкурентов: текст, изображения и демо-парсинг веб-страниц. Backend на **FastAPI**, клиент — мини веб-приложение (HTML + CSS + JS).

## Возможности

| Функция | Описание |
|---------|----------|
| **Анализ текста** | Сильные/слабые стороны, УТП, рекомендации по стратегии |
| **Анализ изображений** | Описание, маркетинговые инсайты, оценка визуального стиля (1–10) |
| **Парсинг URL (демо)** | Извлечение title, H1, первого абзаца + AI-анализ |
| **История** | Последние 10 запросов в `history.json` |

## Быстрый старт

### 1. Установка зависимостей

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Настройка OpenAI

```bash
copy .env.example .env   # Windows
# cp .env.example .env   # macOS / Linux
```

Откройте `.env` и укажите ключ API:

```env
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o-mini
OPENAI_VISION_MODEL=gpt-4o-mini
```

> Для более мощного анализа можно указать `gpt-4.1` или `gpt-4o`.

### 3. Запуск сервера

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Открыть приложение

- **Веб-интерфейс:** [http://localhost:8000](http://localhost:8000)
- **Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)

## Структура проекта

```
├── app/
│   ├── main.py              # Точка входа FastAPI
│   ├── config.py            # Настройки (OpenAI, history)
│   ├── models/schemas.py    # Pydantic-модели
│   ├── routers/api.py       # REST-эндпоинты
│   └── services/
│       ├── openai_service.py
│       ├── parser_service.py
│       └── history_service.py
├── static/                  # Веб-интерфейс
├── history.json             # История запросов (создаётся автоматически)
├── requirements.txt
├── README.md
└── docs.md
```

## API-эндпоинты

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/analyze_text` | Анализ текста конкурента |
| POST | `/analyze_image` | Анализ изображения (multipart) |
| POST | `/parse_demo` | Парсинг URL + анализ |
| GET | `/history` | История последних запросов |

Подробнее — в [docs.md](docs.md).

## Пример запроса (curl)

```bash
curl -X POST http://localhost:8000/analyze_text \
  -H "Content-Type: application/json" \
  -d "{\"text\": \"Наш конкурент предлагает доставку за 30 минут и скидку 20% на первый заказ.\"}"
```

## Требования

- Python 3.10+
- Ключ OpenAI API

## Лицензия

MIT
