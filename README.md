#  Мониторинг конкурентов — AI Ассистент

AI-ассистент для анализа конкурентов в нише **электронной техники и пригона автомобилей**. 
Приложение анализирует тексты, изображения и сайты конкурентов с помощью GPT-4 Vision.

[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-purple.svg)](https://openai.com)

**Проект создан в рамках обучения на платформе Zerocoder **

## 🎯 О проекте

**Ниша:** Магазин электронной техники + пригон автомобилей.

**Цель:** Автоматизировать анализ конкурентов и получать структурированные отчёты по:
- Визуальному дизайну и UX/UI
- Качеству контента и маркетингу
- Элементам доверия и конверсии
- Уникальным торговым предложениям

### ✨ Возможности

-  **Анализ текста** — оценка качества контента, убедительности, ясности, SEO
- 🖼️ **Анализ изображений** — оценка дизайна, подачи товара, цветовой гармонии, типографики
- 🌐 **Парсинг сайтов** — автоматический сбор данных через Selenium + анализ скриншотов через GPT-4 Vision
- 📊 **Оценочные метрики** — design_score, animation_potential, catalog_usability, trust_signals и др.
- 📜 **История запросов** — сохранение всех анализов (последние 10)
- 🖥️ **Desktop приложение** — GUI на PyQt6 (опционально)

## 🏗️ Архитектура
┌─────────────────────────────────────────
│ Frontend (HTML/JS/CSS) │
│ Desktop (PyQt6) ← опционально │
└──────────────┬──────────────────────────
│ HTTP
┌──────────────▼──────────────────────────┐
│ Backend (FastAPI) │
│ ├── OpenAI Service (GPT-4 Vision) │
│ ├── Parser Service (Selenium Chrome) │
│ └── History Service │
└─────────────────────────────────────────┘

## 🚀 Быстрый старт

### 1. Клонирование и установка зависимостей

```bash
# Клонируйте репозиторий
cd competitor-monitor

# Создайте виртуальное окружение
python -m venv venv

# Активируйте окружение
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Установите зависимости
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

Создайте файл `.env` в корне проекта (используйте `env.example.txt` как шаблон):

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
OPENAI_VISION_MODEL=gpt-4o-mini
```

### 3. Запуск приложения

### 4. Запуск backend

```bash
python run.py
```

Приложение будет доступно по адресу: http://localhost:8000


## 📡 API Эндпоинты

| Метод | Эндпоинт | Описание |
|-------|----------|----------|
| POST | `/analyze_text` | Анализ текста конкурента |
| POST | `/analyze_image` | Анализ изображения |
| POST | `/parse_demo` | Парсинг и анализ сайта |
| GET | `/history` | История запросов |
| DELETE | `/history` | Очистка истории |
| GET | `/health` | Проверка работоспособности |


## 📁 Структура проекта

```
competitor-monitor/
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI приложение
│   ├── config.py            # Конфигурация
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py       # Pydantic модели
│   └── services/
│       ├── __init__.py
│       ├── openai_service.py    # Работа с OpenAI API
│       ├── parser_service.py    # Парсинг веб-страниц
│       └── history_service.py   # Управление историей
├── frontend/
│   ├── index.html           # HTML страница
│   ├── styles.css           # Стили
│   └── app.js               # JavaScript логика
├── requirements.txt         # Зависимости Python
├── env.example.txt          # Пример .env файла
├── history.json             # Файл истории (создаётся автоматически)
├── README.md                # Этот файл
└── docs.md                  # Документация API
```

## 🔧 Функциональность

### Анализ текста (`/analyze_text`)

**Принимает:** текст конкурента (минимум 10 символов)

**Возвращает:**
- Сильные стороны (3-5 пунктов)
- Слабые стороны (3-5 пунктов)
- Уникальные предложения
- Рекомендации по улучшению
- Общее резюме
- **content_quality_score** (0-10) — качество контента
- **persuasiveness_score** (0-10) — убедительность
- **clarity_score** (0-10) — ясность текста
- **seo_score** (0-10) — SEO оптимизация

### Анализ изображений (`/analyze_image`)

**Принимает:** изображения PNG, JPG, GIF, WEBP

**Возвращает:**
- Описание изображения
- Маркетинговые инсайты
- **visual_style_score** (0-10)
- **design_score** (0-10)
- **animation_potential** (0-10)
- **product_presentation** (0-10)
- **color_harmony** (0-10)
- **typography_quality** (0-10)
- Рекомендации

### Парсинг сайтов (`/parse_demo`)

**Принимает:** URL сайта

**Процесс:**
1. Selenium Chrome открывает сайт (headless режим)
2. Извлекает: title, h1, первый абзац
3. Делает скриншот страницы
4. Отправляет скриншот + текст в GPT-4 Vision

**Возвращает:**
- Извлечённые данные (title, h1, paragraph)
- **design_score** (0-10)
- **animation_potential** (0-10)
- **catalog_usability** (0-10)
- **trust_signals** (0-10)
- **conversion_elements** (0-10)
- **niche_fit** (0-10)
- Структурированный анализ

### История (`/history`)

- Хранит последние 10 запросов
- Сохраняет тип запроса, краткое описание, время

## 🛠️ Технологии

**Backend:**
- Python 3.9+
- FastAPI 0.104+
- Uvicorn (ASGI сервер)
- Pydantic (валидация данных)

**AI:**
- OpenAI GPT-4o-mini (или GPT-4.1)
- ProxyAPI (OpenAI-совместимый API для России)

**Парсинг:**
- Selenium 4.44+
- ChromeDriver (автоматическая установка)
- WebDriver Manager

**Frontend:**
- Vanilla JavaScript
- CSS3
- HTML5

**Desktop (опционально):**
- PyQt6
- PyInstaller (сборка в .exe)

## 📖 API Документация

После запуска сервера доступна интерактивная документация:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

Подробная документация API в файле [docs.md](docs.md)

## ⚠️ Требования

- Python 3.9+
- OpenAI API ключ с доступом к GPT-4o-mini или GPT-4.1
- Интернет-соединение для работы AI и парсинга

## 👨‍💻 Авторство и благодарности

Этот проект создан в рамках обучения на курсе **промпт-инжиниринг 3.0** платформы [Zerocoder](https://zerocoder.ru).

**Оригинальный код:** Учебный материал промпт-инжиниринг 3.0  
**Автор курса:** Команда Zerocoder  
**Студент (доработка):** [Butrimiov Vladimir]

### 🛠️ Что было доработано в рамках домашнего задания:

- 🎯 **Адаптация под нишу:** магазин электронной техники + пригон автомобилей из Китая, Кореи, Японии
- 📊 **Новые метрики оценки:** 
  - Для текста: `content_quality_score`, `persuasiveness_score`, `clarity_score`, `seo_score`
  - Для изображений: `design_score`, `animation_potential`, `product_presentation`, `color_harmony`, `typography_quality`
  - Для сайтов: `catalog_usability`, `trust_signals`, `conversion_elements`, `niche_fit`
- 🌐 **Интеграция Selenium** для автоматического парсинга сайтов конкурентов
- 🖼️ **Обновлены промпты** для GPT-4 Vision под специфику ниши
- 📝 **Расширены Pydantic схемы** для поддержки новых полей
- 📋 **Обновлена документация** 

---

## 📝 Лицензия

MIT License — проект создан на основе учебных материалов Zerocoder.

