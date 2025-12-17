import axios from 'axios';

const API_BASE = 'http://127.0.0.1:5000/api';

// Создаём экземпляр axios с базовой конфигурацией
const apiClient = axios.create({
  baseURL: API_BASE,
  timeout: 120000, // 2 минуты для парсинга
  headers: {
    'Content-Type': 'application/json',
  },
});

// API методы
export const api = {
  // Проверка здоровья Backend
  healthCheck: () => 
    apiClient.get('/health'),

  // Анализ текста
  analyzeText: (content, model = null) => {
    const body = { content };
    if (model) body.model = model;  // Отправляем model только если он задан
    return apiClient.post('/analyze/text', body);
  },

  // Анализ изображения
  analyzeImage: (imageFile, model = null) => {
    const formData = new FormData();
    formData.append('image', imageFile);
    if (model) {
      formData.append('model', model);
    }
    return apiClient.post('/analyze/image', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },

  // Парсинг одного URL с AI-анализом
  parseUrl: (url, analyze = true) => 
    apiClient.post('/parse/url', { url, analyze }),

  // Автопарсинг всех конкурентов
  parseAuto: () => 
    apiClient.post('/parse/auto'),

  // Сравнительный анализ (наш сайт vs конкурент)
  parseCompare: (ourUrl, competitorUrl) => 
    apiClient.post('/parse/compare', { our_url: ourUrl, competitor_url: competitorUrl }),

  // Получить историю
  getHistory: (type = null, limit = null) => {
    const params = {};
    if (type) params.type = type;
    if (limit) params.limit = limit;
    return apiClient.get('/history', { params });
  },

  // Удалить запись из истории
  deleteHistory: (entryId) => 
    apiClient.delete(`/history/${entryId}`),

  // Получить конфигурацию
  getConfig: () => 
    apiClient.get('/config'),
};

export default api;

