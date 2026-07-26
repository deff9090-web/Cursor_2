# Мониторинг конкурентов (CompetitionMonitor)

Мультимодальный MVP-ассистент для **конкурентной разведки** в e-commerce и digital-маркетинге: анализ текста, изображений и автоматический парсинг сайтов конкурентов с помощью AI.

> **Кейс:** инструмент для маркетолога/продакт-менеджера, который отслеживает конкурентов на маркетплейсах (например, карточки солнечных панелей, баннеры, рекламные тексты). Система собирает контент, оценивает сильные/слабые стороны, даёт рекомендации и метрики вроде `design_score` и `animation_potential` для video/motion-креативов.

## Возможности

| Функция | Описание |
|---------|----------|
| **Анализ текста** | SWOT, УТП, рекомендации, `design_score`, `animation_potential` |
| **Анализ изображений** | Vision AI: описание, палитра, design_score, идеи для motion-рекламы |
| **Парсинг URL (Selenium)** | Headless Chrome: title, H1, абзац + AI-анализ |
| **Batch-парсинг** | `POST /parse_demo/batch` — все URL из `COMPETITOR_URLS` |
| **История** | Последние 10 запросов |
| **Desktop (.exe)** | PyQt6 + PyInstaller — отдельное окно без браузера |

## Архитектура

```
FastAPI (backend)  ←→  OpenAI GPT-4o-mini (text + vision)
       ↑
Selenium (парсинг)       static/ (HTML/CSS/JS UI)
       ↑
PyQt6 QWebEngineView (desktop)  или  браузер
```

## Быстрый старт (веб)

```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt

copy .env.example .env         # укажите OPENAI_API_KEY
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Откройте http://localhost:8000 или запустите `run.bat`.

## Desktop-приложение (PyQt6)

### Сборка

```bash
venv\Scripts\activate
pip install -r requirements-desktop.txt
python build.py
```

Готовый файл: **`dist/CompetitionMonitor.exe`**

### Первый запуск exe

При первом запуске создаётся конфиг:

```
%APPDATA%\CompetitorMonitor\.env
```

Добавьте туда `OPENAI_API_KEY`. История сохраняется в `%APPDATA%\CompetitorMonitor\history.json`.

### Требования для desktop

- Windows 10/11
- Google Chrome (для Selenium-парсинга)

## Конфигурация (.env)

```env
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o-mini
OPENAI_VISION_MODEL=gpt-4o-mini
COMPETITOR_URLS=https://example.com,https://www.wikipedia.org
SELENIUM_HEADLESS=true
```

> **Безопасность:** файл `.env` в `.gitignore` — **не коммитьте API-ключи**. В репозитории только `.env.example` с плейсхолдерами.

## API

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/analyze_text` | AI-анализ текста конкурента |
| POST | `/analyze_image` | AI-анализ изображения (multipart) |
| POST | `/parse_demo` | Selenium-парсинг одного URL + AI |
| POST | `/parse_demo/batch` | Парсинг всех URL из config |
| GET | `/history` | История запросов |

## Структура проекта

```
├── app/
│   ├── main.py                 # FastAPI
│   ├── config.py               # настройки + COMPETITOR_URLS
│   ├── runtime.py              # пути для dev / frozen exe
│   ├── routers/api.py
│   └── services/
│       ├── openai_service.py   # промпты + JSON-ответы
│       ├── parser_service.py   # Selenium
│       └── history_service.py
├── static/                     # веб-UI
├── desktop_app.py              # PyQt6 desktop
├── build.py                    # сборка exe (PyInstaller)
├── test_data/                  # тестовые файлы для API
├── .env.example
└── requirements.txt
```

## Тестирование

```bash
# API-тесты (нужен запущенный сервер)
python test_data/test_analysis_api.py

# Selenium batch
curl -X POST http://localhost:8000/parse_demo/batch
```

## Обратная связь

Репозиторий **публичный** — Issues и Pull Requests приветствуются.

## Лицензия

MIT
