# 🚀 Competitor Monitor Desktop Edition

AI-powered инструмент для комплексного анализа конкурентов с desktop-интерфейсом на PyQt6.

![Status](https://img.shields.io/badge/status-production-green)
![Python](https://img.shields.io/badge/python-3.10+-blue)
![License](https://img.shields.io/badge/license-MIT-blue)

## ✨ Возможности

### 📝 Анализ текстового контента
- Детальный маркетинговый анализ через AI
- Определение целевой аудитории
- Анализ тона и стиля коммуникации
- Выявление сильных и слабых сторон
- Рекомендации по улучшению

### 🖼️ Расширенный анализ изображений
- **8 креативных метрик** (0-10 баллов каждая):
  - Качество дизайна
  - Визуальный стиль
  - Типографика
  - Цветовая палитра
  - Композиция
  - Потенциал анимации
  - Соответствие бренду
  - Эмоциональное воздействие
- Рекомендации по анимации
- Креативные улучшения
- Визуализация оценок

### 🕷️ Автоматический парсинг
- Selenium-based веб-скрапинг
- Полноразмерные скриншоты страниц
- Извлечение метаданных (title, description, keywords)
- Open Graph данные
- Определение технологического стека
- Автопарсинг конкурентов из конфига
- **VPN-aware workflow:** парсинг БЕЗ VPN → AI анализ С VPN

### 🔄 Сравнительный анализ
- Анализ двух сайтов одновременно (ваш vs конкурент)
- AI-driven сравнение сильных/слабых сторон
- Детальные рекомендации по улучшению
- Визуальное и контентное сравнение

### 📊 История анализов
- Сохранение всех анализов
- Фильтрация по типу
- Быстрый доступ к прошлым результатам
- Управление историей

## 🛠️ Технологический стек

### Backend
- **Flask** - REST API
- **OpenRouter API** - AI анализ (Claude, GPT-4, Gemini)
- **Selenium 4** - веб-парсинг
- **Pillow** - обработка изображений
- **BeautifulSoup** - HTML parsing

### Desktop
- **PyQt6** - современный GUI
- **PyInstaller** - сборка в EXE

### Web Frontend
- **React 18** - современный UI
- **Vite** - быстрая сборка
- **Material-UI (MUI)** - красивые компоненты
- **Axios** - HTTP клиент

### AI Models
- `anthropic/claude-3-haiku` - анализ текста
- `anthropic/claude-3.5-sonnet` - анализ изображений (vision)
- `google/gemini-pro` - альтернативные модели

## 🚀 Быстрый старт

### 1. Клонирование репозитория

```bash
git clone https://github.com/yourusername/competitor-analysis-ai.git
cd competitor-analysis-ai
```

### 2. Установка зависимостей

```bash
# Создание виртуального окружения
python -m venv .venv

# Активация (Windows)
.venv\Scripts\activate

# Активация (Linux/Mac)
source .venv/bin/activate

# Установка backend зависимостей
pip install -r requirements.txt

# Установка desktop зависимостей
pip install -r requirements-desktop.txt
```

### 3. Конфигурация

⚠️ **ВАЖНО:** Никогда не коммитьте файл `.env` с вашими API ключами!

Создайте файл `.env` на основе `env.example`:

```env
# OpenRouter Configuration
OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
TEXT_MODEL=anthropic/claude-3-haiku
VISION_MODEL=anthropic/claude-3.5-sonnet

# Backend Configuration
FLASK_HOST=127.0.0.1
FLASK_PORT=5000
DEBUG=False

# Parser Configuration
HEADLESS=True
SCREENSHOT_DIR=data/screenshots
PARSE_TIMEOUT=30

# History
HISTORY_FILE=data/history.json
MAX_HISTORY_ITEMS=1000
```

**Получение OpenRouter API ключа:**
1. Зарегистрируйтесь на [OpenRouter.ai](https://openrouter.ai/)
2. Перейдите в настройки API
3. Создайте новый ключ
4. Добавьте ключ в `.env` файл

### 4. Запуск Backend

```bash
python backend/app.py
```

Backend запустится на `http://127.0.0.1:5000`

### 5. Запуск Desktop приложения

```bash
python desktop/main.py
```

### 6. Запуск Web версии (опционально)

```bash
# Установка зависимостей
cd frontend
npm install

# Запуск dev сервера
npm run dev
```

Web версия будет доступна на `http://localhost:5173`

## 📦 Сборка исполняемого файла

```bash
python desktop/build.py
```

Результат: `dist/CompetitorMonitor.exe` (~50-70 MB)

**Примечание:** Перед запуском EXE убедитесь, что backend запущен!

## 📖 API Документация

### Endpoints

#### Health Check
```http
GET /api/health
```

#### Анализ текста
```http
POST /api/analyze/text
Content-Type: application/json

{
  "content": "текст для анализа",
  "model": "anthropic/claude-3-haiku"
}
```

#### Анализ изображения
```http
POST /api/analyze/image
Content-Type: multipart/form-data

image: <файл>
model: anthropic/claude-3.5-sonnet
```

#### Парсинг URL
```http
POST /api/parse/url
Content-Type: application/json

{
  "url": "https://example.com"
}
```

#### Автопарсинг конкурентов
```http
POST /api/parse/auto
```

Парсит все URL из `backend/config.py`:
- https://dzen.ru
- https://vc.ru
- https://habr.com

#### История
```http
GET /api/history?type=text_analysis&limit=50

DELETE /api/history/{entry_id}
```

Подробнее: [docs/API.md](docs/API.md)

## 🏗️ Архитектура проекта

```
competitor-analysis-ai/
├── backend/                    # Backend API
│   ├── services/              # Бизнес-логика (SOLID)
│   │   ├── openrouter_service.py
│   │   ├── parser_service.py
│   │   └── history_service.py
│   ├── models/                # Модели данных
│   ├── utils/                 # Утилиты
│   ├── config.py              # Конфигурация
│   └── app.py                 # Flask приложение
│
├── desktop/                   # Desktop приложение
│   ├── ui/                    # PyQt6 интерфейс
│   │   ├── tabs/             # Вкладки
│   │   └── widgets/          # Компоненты
│   ├── services/             # API клиент
│   ├── assets/               # Ресурсы (стили, иконки)
│   ├── main.py               # Точка входа
│   └── build.py              # PyInstaller скрипт
│
├── frontend/                  # Web приложение (React)
│   ├── src/
│   │   ├── components/       # React компоненты
│   │   ├── services/         # API клиент
│   │   └── theme/            # MUI тема
│   ├── package.json
│   └── vite.config.js
│
├── data/                      # Данные (в .gitignore)
│   ├── history.json
│   └── screenshots/
│
├── docs/                      # Документация
├── requirements.txt           # Backend зависимости
├── requirements-desktop.txt   # Desktop зависимости
└── README.md
```

Подробнее: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## 🎨 Скриншоты

### Анализ текста
![Text Analysis](docs/screenshots/text_analysis.png)

### Анализ изображений с оценками
![Image Analysis](docs/screenshots/image_analysis.png)

### Парсер конкурентов
![Parser](docs/screenshots/parser.png)

### История анализов
![History](docs/screenshots/history.png)

## 🧪 Примеры использования

### Python API

```python
from backend.services import OpenRouterClient, SeleniumParser
from backend.config import Config

# Анализ текста
client = OpenRouterClient(Config.OPENROUTER_API_KEY, Config.OPENROUTER_BASE_URL)
result = client.analyze_text("Текст конкурента", Config.TEXT_MODEL)
print(result)

# Парсинг сайта
parser = SeleniumParser()
data = parser.parse_url("https://competitor.com")
print(data.to_dict())
```

### Desktop приложение

1. Запустите backend: `python backend/app.py`
2. Запустите desktop: `python desktop/main.py`
3. Выберите вкладку (Текст/Изображение/Парсер)
4. Проанализируйте контент конкурента
5. Просмотрите результаты в истории

## 🔧 Конфигурация конкурентов

Редактируйте `backend/config.py`:

```python
COMPETITOR_URLS: List[str] = [
    "https://dzen.ru",
    "https://vc.ru",
    "https://habr.com",
    "https://your-competitor.com"  # Добавьте своих конкурентов
]
```

## 📝 Принципы разработки

### SOLID
- **Single Responsibility**: каждый модуль выполняет одну задачу
- **Open/Closed**: легко расширяется новыми моделями/источниками
- **Liskov Substitution**: правильное наследование
- **Interface Segregation**: специализированные интерфейсы
- **Dependency Inversion**: зависимости от абстракций

### Google Style Guide
- Python: PEP 8, docstrings, snake_case
- Комментарии на русском для бизнес-логики
- 4 пробела отступ

### Чистота кода
- Без тестовых файлов в production
- Без демо-данных
- Только необходимые зависимости

## 🤝 Вклад в проект

1. Fork репозитория
2. Создайте feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit изменения (`git commit -m 'feat: add amazing feature'`)
4. Push в branch (`git push origin feature/AmazingFeature`)
5. Откройте Pull Request

### Commit convention
- `feat:` - новая функциональность
- `fix:` - исправление бага
- `docs:` - документация
- `style:` - форматирование
- `refactor:` - рефакторинг
- `test:` - тесты
- `build:` - сборка

## 🐛 Troubleshooting

### Backend не запускается
```bash
# Проверьте .env файл
# Убедитесь, что OPENROUTER_API_KEY заполнен
python backend/app.py
```

### Desktop не подключается к backend
```bash
# Убедитесь, что backend запущен на порту 5000
curl http://127.0.0.1:5000/api/health
```

### Selenium не работает
```bash
# Установите ChromeDriver автоматически
pip install webdriver-manager

# Или скачайте вручную:
# https://chromedriver.chromium.org/
```

### PyInstaller ошибки
```bash
# Очистите кэш и пересоберите
python desktop/build.py
```

## 📄 Лицензия

MIT License - см. [LICENSE](LICENSE)

## 👨‍💻 Автор

Создано с ❤️ для анализа конкурентов

## 🔗 Полезные ссылки

- [OpenRouter Documentation](https://openrouter.ai/docs)
- [PyQt6 Documentation](https://doc.qt.io/qtforpython-6/)
- [Selenium Documentation](https://selenium-python.readthedocs.io/)
- [Flask Documentation](https://flask.palletsprojects.com/)

## 🎯 Roadmap

- [x] Сравнение конкурентов side-by-side ✅
- [x] Web версия (React) ✅
- [x] VPN-aware парсинг ✅
- [ ] Экспорт результатов в PDF/Excel
- [ ] Scheduled автопарсинг
- [ ] Email уведомления об изменениях
- [ ] Dashboard с аналитикой
- [ ] Multi-language поддержка
- [ ] Cloud sync истории

---

**Competitor Monitor** - Ваш AI-ассистент в конкурентной разведке! 🚀

