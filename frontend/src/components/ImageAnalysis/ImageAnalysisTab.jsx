import { useState } from 'react'
import {
  Box,
  Button,
  Card,
  CardContent,
  Typography,
  CircularProgress,
  Grid,
  LinearProgress,
  Divider,
  Chip,
} from '@mui/material'
import { useDropzone } from 'react-dropzone'
import { CloudUpload as UploadIcon, Send as SendIcon, Delete as DeleteIcon } from '@mui/icons-material'
import { api } from '../../services/api'

export default function ImageAnalysisTab({ showSnackbar }) {
  const [selectedFile, setSelectedFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp']
    },
    multiple: false,
    onDrop: (acceptedFiles) => {
      if (acceptedFiles.length > 0) {
        const file = acceptedFiles[0]
        setSelectedFile(file)
        setPreview(URL.createObjectURL(file))
        setResult(null)
      }
    }
  })

  const handleAnalyze = async () => {
    if (!selectedFile) {
      showSnackbar('Выберите изображение для анализа', 'warning')
      return
    }

    setLoading(true)
    try {
      const response = await api.analyzeImage(selectedFile)
      setResult(response.data.result)
      showSnackbar('Анализ завершён успешно!', 'success')
    } catch (error) {
      showSnackbar(`Ошибка анализа: ${error.response?.data?.error || error.message}`, 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleClear = () => {
    setSelectedFile(null)
    setPreview(null)
    setResult(null)
  }

  const scores = result ? [
    { label: 'Качество дизайна', value: result.design_score },
    { label: 'Визуальный стиль', value: result.visual_style_score },
    { label: 'Типографика', value: result.typography_score },
    { label: 'Цветовая палитра', value: result.color_palette_score },
    { label: 'Композиция', value: result.composition_score },
    { label: 'Потенциал анимации', value: result.animation_potential },
    { label: 'Соответствие бренду', value: result.brand_consistency },
    { label: 'Эмоциональное воздействие', value: result.emotional_impact },
  ] : []

  const averageScore = result ? scores.reduce((sum, s) => sum + s.value, 0) / scores.length : 0

  const getScoreColor = (score) => {
    if (score >= 8) return 'success.main'
    if (score >= 6) return 'primary.main'
    if (score >= 4) return 'warning.main'
    return 'error.main'
  }

  return (
    <Box>
      <Typography variant="h5" gutterBottom sx={{ color: 'primary.main', fontWeight: 700 }}>
        🖼️ Анализ изображений
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
        Загрузите изображение для получения детального креативного анализа с оценками и рекомендациями
      </Typography>

      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Загрузка изображения
              </Typography>

              {!preview ? (
                <Box
                  {...getRootProps()}
                  sx={{
                    border: '2px dashed',
                    borderColor: isDragActive ? 'primary.main' : 'divider',
                    borderRadius: 2,
                    p: 4,
                    textAlign: 'center',
                    cursor: 'pointer',
                    bgcolor: isDragActive ? 'action.hover' : 'transparent',
                    transition: 'all 0.3s',
                    '&:hover': {
                      borderColor: 'primary.main',
                      bgcolor: 'action.hover',
                    },
                    mb: 2,
                  }}
                >
                  <input {...getInputProps()} />
                  <UploadIcon sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
                  <Typography variant="h6" gutterBottom>
                    {isDragActive ? 'Отпустите файл здесь' : 'Перетащите изображение сюда'}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    или нажмите для выбора
                  </Typography>
                  <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
                    Поддерживаются: PNG, JPG, JPEG, GIF, WEBP, BMP
                  </Typography>
                </Box>
              ) : (
                <>
                  <Box
                    sx={{
                      position: 'relative',
                      width: '100%',
                      height: 300,
                      borderRadius: 2,
                      overflow: 'hidden',
                      mb: 2,
                      bgcolor: 'background.default',
                    }}
                  >
                    <img
                      src={preview}
                      alt="Preview"
                      style={{
                        width: '100%',
                        height: '100%',
                        objectFit: 'contain',
                      }}
                    />
                  </Box>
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
                    <Button
                      variant="outlined"
                      onClick={handleClear}
                      disabled={loading}
                      startIcon={<DeleteIcon />}
                    >
                      Очистить
                    </Button>
                  </Box>
                </>
              )}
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

                <Box sx={{ mb: 3, textAlign: 'center' }}>
                  <Typography variant="h3" sx={{ color: 'secondary.main', fontWeight: 700 }}>
                    {averageScore.toFixed(1)}/10
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Средняя оценка
                  </Typography>
                </Box>

                <Divider sx={{ my: 2 }} />

                <Typography variant="subtitle1" fontWeight={600} gutterBottom>
                  Детальные оценки
                </Typography>

                {scores.map((score, index) => (
                  <Box key={index} sx={{ mb: 2 }}>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                      <Typography variant="body2">{score.label}</Typography>
                      <Typography variant="body2" fontWeight={600} sx={{ color: getScoreColor(score.value) }}>
                        {score.value}/10
                      </Typography>
                    </Box>
                    <LinearProgress
                      variant="determinate"
                      value={(score.value / 10) * 100}
                      sx={{
                        height: 8,
                        borderRadius: 1,
                        bgcolor: 'action.hover',
                        '& .MuiLinearProgress-bar': {
                          bgcolor: getScoreColor(score.value),
                        },
                      }}
                    />
                  </Box>
                ))}

                <Divider sx={{ my: 2 }} />

                {result.animation_recommendations && result.animation_recommendations.length > 0 && (
                  <Box sx={{ mb: 3 }}>
                    <Typography variant="subtitle1" fontWeight={600} gutterBottom sx={{ color: 'secondary.main' }}>
                      🎬 Рекомендации по анимации
                    </Typography>
                    <Box component="ul" sx={{ pl: 2, my: 1 }}>
                      {result.animation_recommendations.map((rec, index) => (
                        <Typography component="li" key={index} variant="body2" color="text.secondary" sx={{ mb: 0.5 }}>
                          {rec}
                        </Typography>
                      ))}
                    </Box>
                  </Box>
                )}

                {result.creative_improvements && result.creative_improvements.length > 0 && (
                  <Box>
                    <Typography variant="subtitle1" fontWeight={600} gutterBottom sx={{ color: 'secondary.main' }}>
                      💡 Креативные улучшения
                    </Typography>
                    <Box component="ul" sx={{ pl: 2, my: 1 }}>
                      {result.creative_improvements.map((improvement, index) => (
                        <Typography component="li" key={index} variant="body2" color="text.secondary" sx={{ mb: 0.5 }}>
                          {improvement}
                        </Typography>
                      ))}
                    </Box>
                  </Box>
                )}

                {result.overall_analysis && (
                  <>
                    <Divider sx={{ my: 2 }} />
                    <Box>
                      <Typography variant="subtitle1" fontWeight={600} gutterBottom>
                        📊 Общий вывод
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {result.overall_analysis}
                      </Typography>
                    </Box>
                  </>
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
                  Загрузите изображение и нажмите "Анализировать"
                </Typography>
              </CardContent>
            </Card>
          )}
        </Grid>
      </Grid>
    </Box>
  )
}

