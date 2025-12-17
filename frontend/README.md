# Competitor Monitor - Web Edition

Веб-версия приложения для анализа конкурентов.

## 🚀 Быстрый старт

### 1. Установка зависимостей

```bash
cd frontend
npm install
```

### 2. Запуск в режиме разработки

```bash
npm run dev
```

Приложение откроется на `http://localhost:5173`

### 3. Сборка для production

```bash
npm run build
```

Результат будет в папке `dist/`

## ⚙️ Конфигурация

### API Backend

По умолчанию подключается к `http://127.0.0.1:5000/api`

Изменить можно в `src/services/api.js`:

```javascript
const API_BASE = 'http://127.0.0.1:5000/api';
```

### Vite Proxy

Прокси настроен в `vite.config.js` для избежания CORS:

```javascript
proxy: {
  '/api': {
    target: 'http://127.0.0.1:5000',
    changeOrigin: true
  }
}
```

## 📂 Структура

```
frontend/
├── src/
│   ├── components/        Компоненты React
│   │   ├── TextAnalysis/  Анализ текста
│   │   ├── ImageAnalysis/ Анализ изображений
│   │   ├── Parser/        Парсер
│   │   └── History/       История
│   │
│   ├── services/          API клиент
│   │   └── api.js
│   │
│   ├── theme/             Material-UI тема
│   │   └── theme.js
│   │
│   ├── App.jsx            Главный компонент
│   └── main.jsx           Точка входа
│
├── index.html             HTML шаблон
├── vite.config.js         Конфигурация Vite
└── package.json           Зависимости
```

## 🎨 Технологии

- **React 18** - UI библиотека
- **Vite** - Сборщик и dev сервер
- **Material-UI** - Компоненты и стили
- **Axios** - HTTP клиент
- **React Dropzone** - Drag & Drop для изображений

## 🔌 Интеграция с Backend

Убедитесь что Backend запущен на `http://127.0.0.1:5000`:

```bash
# В корне проекта
python backend/app.py
```

## 📝 Доступные скрипты

```bash
npm run dev      # Запуск dev сервера
npm run build    # Сборка production
npm run preview  # Предпросмотр production сборки
```

## 🌐 Развертывание

### Локально

```bash
npm run build
npm run preview
```

### На сервере

1. Соберите проект: `npm run build`
2. Скопируйте содержимое `dist/` на сервер
3. Настройте веб-сервер (nginx, Apache) для обслуживания статики

## 🔧 Troubleshooting

### Backend недоступен

Проверьте:
1. Backend запущен: `python backend/app.py`
2. Порт 5000 свободен
3. CORS настроен в Flask (Flask-CORS установлен)

### CORS ошибки

Backend использует Flask-CORS для разрешения запросов с frontend.

---

**Готово к работе!** 🎉

