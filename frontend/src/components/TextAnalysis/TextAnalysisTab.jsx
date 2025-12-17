import { useState } from 'react'
import {
  Box,
  TextField,
  Button,
  Card,
  CardContent,
  Typography,
  CircularProgress,
  Grid,
  Chip,
  Divider,
} from '@mui/material'
import { Send as SendIcon } from '@mui/icons-material'
import { api } from '../../services/api'

export default function TextAnalysisTab({ showSnackbar }) {
  const [content, setContent] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)

  const handleAnalyze = async () => {
    if (!content.trim()) {
      showSnackbar('Введите текст для анализа', 'warning')
      return
    }

    if (content.trim().length < 10) {
      showSnackbar('Текст слишком короткий (минимум 10 символов)', 'warning')
      return
    }

    setLoading(true)
    try {
      const response = await api.analyzeText(content)
      setResult(response.data.result)
      showSnackbar('Анализ завершён успешно!', 'success')
    } catch (error) {
      showSnackbar(`Ошибка анализа: ${error.response?.data?.error || error.message}`, 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleClear = () => {
    setContent('')
    setResult(null)
  }

  return (
    <Box>
      <Typography variant="h5" gutterBottom sx={{ color: 'primary.main', fontWeight: 700 }}>
        📝 Анализ текстового контента
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
        Вставьте текст конкурента для детального маркетингового анализа через AI
      </Typography>

      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Текст для анализа
              </Typography>
              <TextField
                fullWidth
                multiline
                rows={15}
                value={content}
                onChange={(e) => setContent(e.target.value)}
                placeholder="Вставьте текст конкурента для анализа...

Например:
- Описание продукта
- Рекламное объявление
- Статью или пост
- Email рассылку"
                variant="outlined"
                sx={{ mb: 2 }}
              />
              <Box sx={{ display: 'flex', gap: 2 }}>
                <Button
                  variant="contained"
                  onClick={handleAnalyze}
                  disabled={loading}
                  startIcon={loading ? <CircularProgress size={20} /> : <SendIcon />}
                  fullWidth
                >
                  {loading ? 'Анализирую...' : 'Анализировать'}
                </Button>
                <Button variant="outlined" onClick={handleClear} disabled={loading}>
                  Очистить
                </Button>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          {result ? (
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom sx={{ color: 'primary.main' }}>
                  Результаты анализа
                </Typography>

                {result.analysis.main_topics && (
                  <Box sx={{ mb: 3 }}>
                    <Typography variant="subtitle1" fontWeight={600} gutterBottom>
                      Основные темы
                    </Typography>
                    <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                      {result.analysis.main_topics.map((topic, index) => (
                        <Chip key={index} label={topic} color="primary" variant="outlined" />
                      ))}
                    </Box>
                  </Box>
                )}

                {result.analysis.target_audience && (
                  <Box sx={{ mb: 3 }}>
                    <Typography variant="subtitle1" fontWeight={600} gutterBottom>
                      Целевая аудитория
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {result.analysis.target_audience}
                    </Typography>
                  </Box>
                )}

                {result.analysis.tone && (
                  <Box sx={{ mb: 3 }}>
                    <Typography variant="subtitle1" fontWeight={600} gutterBottom>
                      Тон и стиль
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {result.analysis.tone}
                    </Typography>
                  </Box>
                )}

                <Divider sx={{ my: 2 }} />

                {result.analysis.strengths && result.analysis.strengths.length > 0 && (
                  <Box sx={{ mb: 3 }}>
                    <Typography variant="subtitle1" fontWeight={600} gutterBottom sx={{ color: 'success.main' }}>
                      ✅ Сильные стороны
                    </Typography>
                    <Box component="ul" sx={{ pl: 2, my: 1 }}>
                      {result.analysis.strengths.map((strength, index) => (
                        <Typography component="li" key={index} variant="body2" color="text.secondary" sx={{ mb: 0.5 }}>
                          {strength}
                        </Typography>
                      ))}
                    </Box>
                  </Box>
                )}

                {result.analysis.weaknesses && result.analysis.weaknesses.length > 0 && (
                  <Box sx={{ mb: 3 }}>
                    <Typography variant="subtitle1" fontWeight={600} gutterBottom sx={{ color: 'error.main' }}>
                      ⚠️ Слабые стороны
                    </Typography>
                    <Box component="ul" sx={{ pl: 2, my: 1 }}>
                      {result.analysis.weaknesses.map((weakness, index) => (
                        <Typography component="li" key={index} variant="body2" color="text.secondary" sx={{ mb: 0.5 }}>
                          {weakness}
                        </Typography>
                      ))}
                    </Box>
                  </Box>
                )}

                {result.analysis.recommendations && result.analysis.recommendations.length > 0 && (
                  <Box>
                    <Typography variant="subtitle1" fontWeight={600} gutterBottom sx={{ color: 'secondary.main' }}>
                      💡 Рекомендации
                    </Typography>
                    <Box component="ul" sx={{ pl: 2, my: 1 }}>
                      {result.analysis.recommendations.map((recommendation, index) => (
                        <Typography component="li" key={index} variant="body2" color="text.secondary" sx={{ mb: 0.5 }}>
                          {recommendation}
                        </Typography>
                      ))}
                    </Box>
                  </Box>
                )}
              </CardContent>
            </Card>
          ) : (
            <Card sx={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h6" color="text.secondary">
                  Результаты анализа появятся здесь
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                  Введите текст и нажмите "Анализировать"
                </Typography>
              </CardContent>
            </Card>
          )}
        </Grid>
      </Grid>
    </Box>
  )
}

