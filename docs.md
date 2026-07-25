# Документация — Мониторинг конкурентов

## Структура проекта

```
Cursor_2/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI-приложение, CORS, статика
│   ├── config.py               # Settings через pydantic-settings + .env
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py          # Request/Response модели
│   ├── routers/
│   │   ├── __init__.py
│   │   └── api.py              # Эндпоинты API
│   └── services/
│       ├── __init__.py
│       ├── openai_service.py   # Интеграция с OpenAI (текст + vision)
│       ├── parser_service.py   # HTTP-парсинг веб-страниц
│       └── history_service.py  # Персистентная история в JSON
├── static/
│   ├── index.html              # Веб-интерфейс
│   ├── style.css
│   └── app.js
├── .env.example
├── requirements.txt
├── history.json                # Автосоздаётся при первом запросе
├── README.md
└── docs.md
```

### Слои архитектуры

```mermaid
flowchart LR
    UI[Web UI / static] --> API[FastAPI routers]
    API --> OpenAI[OpenAI Service]
    API --> Parser[Parser Service]
    API --> History[History Service]
    OpenAI --> GPT[OpenAI API]
    Parser --> HTTP[External URLs]
    History --> JSON[history.json]
```

---

## Описание API

Базовый URL: `http://localhost:8000`

Все ответы — JSON. При ошибках возвращается:

```json
{
  "detail": "Описание ошибки"
}
```

### POST `/analyze_text`

Анализ конкурентного текста через LLM.

**Request body:**

```json
{
  "text": "Текст конкурента для анализа (минимум 10 символов)"
}
```

**Response:**

```json
{
  "strengths": ["..."],
  "weaknesses": ["..."],
  "unique_offers": ["..."],
  "recommendations": ["..."],
  "summary": "Краткое резюме"
}
```

**Пример curl:**

```bash
curl -X POST http://localhost:8000/analyze_text \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Компания X предлагает подписку на кофе с бесплатной доставкой и персонализацией вкуса через AI-приложение."
  }'
```

---

### POST `/analyze_image`

Анализ изображения конкурента (баннер, сайт, упаковка). Использует vision-модель OpenAI.

**Request:** `multipart/form-data`

| Поле | Тип | Описание |
|------|-----|----------|
| `file` | file | Изображение (JPEG, PNG, WebP, GIF), до 10 МБ |

**Response:**

```json
{
  "description": "Подробное описание изображения",
  "marketing_insights": ["..."],
  "visual_style_score": 8,
  "visual_style_assessment": "Оценка визуального стиля",
  "color_palette": ["#1a1a2e", "синий"],
  "suggestions": ["..."]
}
```

**Пример curl:**

```bash
curl -X POST http://localhost:8000/analyze_image \
  -F "file=@banner.jpg"
```

---

### POST `/parse_demo`

Демо-сбор данных с внешнего URL: HTTP GET → извлечение `title`, `h1`, первого абзаца → передача в LLM.

**Request body:**

```json
{
  "url": "https://example.com"
}
```

**Response:**

```json
{
  "url": "https://example.com",
  "parsed": {
    "title": "Example Domain",
    "h1": "Example Domain",
    "first_paragraph": "This domain is for use in illustrative examples..."
  },
  "analysis": {
    "strengths": ["..."],
    "weaknesses": ["..."],
    "unique_offers": ["..."],
    "recommendations": ["..."],
    "summary": "..."
  }
}
```

**Пример curl:**

```bash
curl -X POST http://localhost:8000/parse_demo \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

---

### GET `/history`

Возвращает последние 10 запросов из `history.json`.

**Response:**

```json
{
  "entries": [
    {
      "id": "uuid",
      "type": "text",
      "timestamp": "2026-07-25T20:00:00Z",
      "input_preview": "Первые 200 символов ввода",
      "result_summary": "Краткое резюме результата",
      "full_result": { }
    }
  ],
  "total": 1
}
```

**Пример curl:**

```bash
curl http://localhost:8000/history
```

---

## Конфигурация OpenAI

Файл `.env`:

| Переменная | По умолчанию | Описание |
|------------|--------------|----------|
| `OPENAI_API_KEY` | — | API-ключ OpenAI (обязателен) |
| `OPENAI_MODEL` | `gpt-4o-mini` | Модель для текстового анализа |
| `OPENAI_VISION_MODEL` | `gpt-4o-mini` | Модель для анализа изображений |
| `HISTORY_FILE` | `history.json` | Путь к файлу истории |
| `HISTORY_MAX_ENTRIES` | `10` | Максимум записей в истории |

Рекомендуемые модели:

- **gpt-4o-mini** — быстро и экономично (по умолчанию)
- **gpt-4o** — лучшее качество vision + текст
- **gpt-4.1** — расширенный текстовый анализ

---

## Мультимодальные функции

### 1. Текстовый анализ

Пользователь отправляет произвольный текст конкурента (реклама, описание продукта, landing copy). Модель возвращает структурированную аналитику:

- **strengths** — сильные стороны конкурента
- **weaknesses** — слабые стороны
- **unique_offers** — уникальные предложения (УТП)
- **recommendations** — рекомендации по улучшению собственной стратегии
- **summary** — executive summary

Язык ответа совпадает с языком входного текста.

### 2. Анализ изображений (Vision)

Пользователь загружает изображение. Backend кодирует его в base64 и отправляет в OpenAI Vision API (`image_url` с data URI).

Модель анализирует:

- визуальную композицию и содержание;
- маркетинговые сообщения на изображении;
- цветовую палитру и стиль бренда;
- числовую оценку качества дизайна (1–10);
- рекомендации для улучшения собственного визуала.

### 3. Парсинг + анализ (демо)

Комбинированный pipeline:

1. `ParserService` делает HTTP GET по URL
2. BeautifulSoup извлекает метаданные страницы
3. `OpenAIService` анализирует собранный контент как конкурентный текст

> Ограничение: некоторые сайты блокируют ботов или требуют JavaScript-рендеринг — для MVP используется простой HTTP-парсинг.

### 4. История запросов

Каждый успешный вызов `/analyze_text`, `/analyze_image`, `/parse_demo` сохраняется в `history.json`. Хранится до 10 последних записей с полным результатом для просмотра в UI.

---

## Веб-интерфейс

Открывается по адресу `/`. Четыре вкладки:

1. **Текст** — textarea + кнопка анализа
2. **Изображение** — drag-and-drop загрузка + preview
3. **Парсинг URL** — поле URL + демо-парсер
4. **История** — список последних запросов (клик → показ полного результата)

Правая панель отображает структурированные результаты в реальном времени.

---

## Коды ошибок

| HTTP | Причина |
|------|---------|
| 400 | Невалидный ввод (короткий текст, не изображение, ошибка парсинга URL) |
| 502 | Ошибка OpenAI API |
| 503 | `OPENAI_API_KEY` не задан |

---

## Swagger / OpenAPI

Интерактивная документация: [http://localhost:8000/docs](http://localhost:8000/docs)

ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)
