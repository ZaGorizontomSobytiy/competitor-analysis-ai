# 📘 Пошаговая инструкция по запуску Competitor Monitor

## ✅ Что было исправлено

**OpenRouter интеграция обновлена:**
- ✅ Использует `OpenAI SDK` (как в вашем отлаженном коде)
- ✅ Добавлена зависимость `openai==1.12.0` в requirements.txt
- ✅ Убраны ошибки с requests, теперь стабильная работа

---

## 📋 Шаг 1: Проверка системных требований

### Windows:
```bash
# Проверьте Python (нужен 3.10+)
python --version

# Должно быть: Python 3.10.x или выше
```

### Что нужно установить:
1. **Python 3.10+** - [Скачать](https://www.python.org/downloads/)
2. **Git** (опционально) - для клонирования
3. **Chrome браузер** - для Selenium парсера

---

## 🚀 Шаг 2: Установка проекта

### Вариант A: Автоматическая установка (рекомендуется)

```bash
# Запустите установочный скрипт
install.bat

# Скрипт автоматически:
# - Создаст виртуальное окружение .venv
# - Установит все зависимости (backend + desktop)
# - Создаст .env файл из шаблона
```

### Вариант B: Ручная установка

```bash
# 1. Создайте виртуальное окружение
python -m venv .venv

# 2. Активируйте его
# Windows:
.venv\Scripts\activate

# Linux/macOS:
source .venv/bin/activate

# 3. Установите зависимости
pip install -r requirements.txt
pip install -r requirements-desktop.txt

# 4. Создайте .env файл
copy env.example .env
# или на Linux/macOS:
cp env.example .env
```

**Ожидайте ~2-5 минут** на установку всех пакетов.

---

## 🔑 Шаг 3: Получение OpenRouter API ключа

### 3.1 Регистрация на OpenRouter

1. Откройте [https://openrouter.ai/](https://openrouter.ai/)
2. Нажмите **"Sign Up"** (или войдите через Google/GitHub)
3. Подтвердите email

### 3.2 Создание API ключа

1. После входа перейдите в **"API Keys"** (в меню)
2. Нажмите **"Create Key"**
3. Дайте имя ключу (например: "Competitor Monitor")
4. **Скопируйте ключ** - он выглядит так: `sk-or-v1-...`

⚠️ **ВАЖНО:** Ключ показывается только один раз! Сохраните его.

### 3.3 Добавление ключа в проект

Откройте файл `.env` (в корне проекта) любым текстовым редактором:

```env
# Вставьте ваш ключ сюда:
OPENROUTER_API_KEY=sk-or-v1-ваш_реальный_ключ_здесь

# Остальные настройки оставьте как есть:
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
TEXT_MODEL=anthropic/claude-3-haiku
VISION_MODEL=openai/gpt-4-vision-preview
```

**Пример правильного .env:**
```env
OPENROUTER_API_KEY=sk-or-v1-1234567890abcdef
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
TEXT_MODEL=anthropic/claude-3-haiku
VISION_MODEL=openai/gpt-4-vision-preview

FLASK_HOST=127.0.0.1
FLASK_PORT=5000
DEBUG=False

HEADLESS=True
SCREENSHOT_DIR=data/screenshots
PARSE_TIMEOUT=30

HISTORY_FILE=data/history.json
MAX_HISTORY_ITEMS=1000
```

Сохраните файл!

---

## ▶️ Шаг 4: Запуск Backend API

### Windows:

```bash
# Двойной клик на файл:
start_backend.bat

# ИЛИ в командной строке:
.venv\Scripts\activate
python backend/app.py
```

### Linux/macOS:

```bash
chmod +x start_backend.sh
./start_backend.sh

# ИЛИ:
source .venv/bin/activate
python backend/app.py
```

### ✅ Проверка успешного запуска:

Вы должны увидеть:

```
🚀 Starting Competitor Monitor API...
📍 Server: http://127.0.0.1:5000
🤖 Text Model: anthropic/claude-3-haiku
👁️  Vision Model: openai/gpt-4-vision-preview
🕷️  Competitor URLs: 3
 * Running on http://127.0.0.1:5000
```

**Тест API:**
Откройте браузер: [http://127.0.0.1:5000/api/health](http://127.0.0.1:5000/api/health)

Должны увидеть:
```json
{
  "status": "ok",
  "message": "Competitor Monitor API is running"
}
```

---

## 🖥️ Шаг 5: Запуск Desktop приложения

**⚠️ НЕ ЗАКРЫВАЙТЕ окно с backend!** Откройте **НОВОЕ** окно терминала.

### Windows:

```bash
# Двойной клик на файл:
start_desktop.bat

# ИЛИ в новом окне командной строки:
.venv\Scripts\activate
python desktop/main.py
```

### Linux/macOS:

```bash
# В новом терминале:
./start_desktop.sh

# ИЛИ:
source .venv/bin/activate
python desktop/main.py
```

### ✅ Проверка успешного запуска:

1. Откроется окно приложения
2. В статус-баре внизу должно быть: **✅ Подключено к backend**
3. Вы увидите 4 вкладки:
   - 📝 Анализ текста
   - 🖼️ Анализ изображений
   - 🕷️ Парсер
   - 📊 История

---

## 🎯 Шаг 6: Первое использование

### Тест 1: Анализ текста

1. Перейдите на вкладку **"📝 Анализ текста"**
2. Вставьте текст (например):
   ```
   Новый iPhone 15 Pro Max - революционный смартфон с титановым корпусом,
   мощным процессором A17 Pro и профессиональной камерой 48MP.
   Доступен в 4 цветах по цене от 99,990₽.
   ```
3. Нажмите **"🔍 Анализировать"**
4. Подождите 5-15 секунд
5. Увидите результат с анализом

### Тест 2: Анализ изображения

1. Перейдите на вкладку **"🖼️ Анализ изображений"**
2. Перетащите любое изображение в серую зону
   - ИЛИ кликните и выберите файл
3. Увидите preview изображения
4. Нажмите **"🔍 Анализировать"**
5. Подождите 10-30 секунд
6. Увидите **8 оценок** (0-10) + рекомендации

### Тест 3: Парсер

1. Перейдите на вкладку **"🕷️ Парсер"**
2. Введите URL (например): `https://habr.com`
3. Нажмите **"🔍 Парсить"**
4. Подождите ~30 секунд
5. Увидите:
   - Title, description
   - Keywords
   - Tech stack (React, Analytics)
   - Путь к скриншоту

### Тест 4: Автопарсинг

1. На вкладке **"🕷️ Парсер"**
2. Нажмите **"🚀 Автопарсинг (dzen.ru, vc.ru, habr.com)"**
3. Подтвердите
4. Подождите ~2-3 минуты
5. Увидите данные со всех 3 сайтов

---

## 🐛 Устранение проблем

### ❌ "Backend недоступен"

**Причины:**
1. Backend не запущен
2. Неправильный порт

**Решение:**
```bash
# Запустите backend:
start_backend.bat

# Проверьте в браузере:
http://127.0.0.1:5000/api/health
```

---

### ❌ "OPENROUTER_API_KEY is required"

**Причина:** API ключ не добавлен в `.env`

**Решение:**
1. Откройте файл `.env`
2. Найдите строку: `OPENROUTER_API_KEY=`
3. Добавьте ваш ключ после `=`
4. Сохраните файл
5. Перезапустите backend

---

### ❌ "OpenRouter API error: 401"

**Причина:** Неверный API ключ

**Решение:**
1. Проверьте ключ на [OpenRouter.ai](https://openrouter.ai/)
2. Убедитесь, что скопировали правильно (без пробелов)
3. Создайте новый ключ если нужно
4. Обновите `.env`

---

### ❌ "OpenRouter API error: 402"

**Причина:** Недостаточно средств на балансе OpenRouter

**Решение:**
1. Пополните баланс на [OpenRouter.ai](https://openrouter.ai/)
2. Минимум $5 рекомендуется
3. Стоимость запроса: ~$0.001-0.01

---

### ❌ Selenium ошибки

**Причина:** Chrome driver не найден

**Решение:**
```bash
# Переустановите selenium и webdriver-manager
pip install --upgrade selenium webdriver-manager

# Драйвер скачается автоматически при первом запуске
```

---

### ❌ Долгая загрузка при анализе

**Это нормально:**
- Текст: 5-15 секунд
- Изображение: 10-30 секунд
- Парсинг: 20-60 секунд
- Автопарсинг: 2-5 минут

Подождите, пока кнопка вернется в нормальное состояние.

---

## 📦 Шаг 7: Сборка в EXE (опционально)

Если хотите создать исполняемый файл:

```bash
# Активируйте venv
.venv\Scripts\activate

# Запустите сборку
python desktop/build.py

# Подождите 2-5 минут

# Результат:
dist\CompetitorMonitor.exe
```

**⚠️ Важно:** Backend всё равно нужно запускать отдельно!

---

## 📁 Структура проекта после установки

```
competitor-analysis-ai/
├── .venv/                    # Виртуальное окружение
├── .env                      # ВАШ конфиг (НЕ в Git!)
├── backend/                  # Backend API
├── desktop/                  # Desktop приложение
├── data/                     # Создается автоматически
│   ├── history.json          # История анализов
│   └── screenshots/          # Скриншоты парсера
├── start_backend.bat         # Запуск backend
├── start_desktop.bat         # Запуск desktop
└── install.bat               # Установка
```

---

## ✅ Чеклист готовности

Перед использованием убедитесь:

- [x] Python 3.10+ установлен
- [x] Виртуальное окружение создано (`.venv/`)
- [x] Все зависимости установлены
- [x] Файл `.env` создан
- [x] OpenRouter API ключ добавлен в `.env`
- [x] Backend запущен и отвечает на `/api/health`
- [x] Desktop приложение запущено
- [x] Статус "✅ Подключено к backend"

---

## 🎓 Дополнительные материалы

- [README.md](README.md) - Полное описание проекта
- [QUICKSTART.md](QUICKSTART.md) - Быстрый старт
- [docs/API.md](docs/API.md) - API документация
- [docs/BUILD.md](docs/BUILD.md) - Сборка EXE
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) - Архитектура

---

## 💰 Стоимость использования

OpenRouter цены (примерно):
- **Claude-3-Haiku** (текст): $0.00025 / 1K токенов (~$0.001 за запрос)
- **GPT-4-Vision** (изображение): $0.01 / запрос
- **Средний бюджет:** $5-10 хватит на 500-1000 анализов

---

## 🆘 Нужна помощь?

1. Проверьте этот файл (INSTALLATION_GUIDE.md)
2. Прочитайте раздел "Устранение проблем"
3. Проверьте логи backend в терминале
4. Откройте Issue на GitHub

---

**Готово! Теперь вы можете анализировать конкурентов!** 🚀

