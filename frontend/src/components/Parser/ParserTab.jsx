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
  Alert,
} from '@mui/material'
import { Send as SendIcon, RocketLaunch as RocketIcon } from '@mui/icons-material'
import { api } from '../../services/api'

export default function ParserTab({ showSnackbar }) {
  const [url, setUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [autoLoading, setAutoLoading] = useState(false)
  const [compareLoading, setCompareLoading] = useState(false)
  const [results, setResults] = useState([])
  const [ourUrl, setOurUrl] = useState('')
  const [competitorUrl, setCompetitorUrl] = useState('')
  const [comparisonResult, setComparisonResult] = useState(null)

  const handleParseUrl = async () => {
    if (!url.trim()) {
      showSnackbar('Введите URL для парсинга', 'warning')
      return
    }

    if (!url.startsWith('http://') && !url.startsWith('https://')) {
      showSnackbar('URL должен начинаться с http:// или https://', 'warning')
      return
    }

    setLoading(true)
    try {
      const response = await api.parseUrl(url, true)  // Включаем AI-анализ
      setResults([response.data.result])
      showSnackbar('Парсинг завершён успешно!', 'success')
    } catch (error) {
      showSnackbar(`Ошибка парсинга: ${error.response?.data?.error || error.message}`, 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleAutoParse = async () => {
    setAutoLoading(true)
    try {
      const response = await api.parseAuto()
      setResults(response.data.results)
      showSnackbar(`Автопарсинг завершён! Обработано ${response.data.total} сайтов`, 'success')
    } catch (error) {
      showSnackbar(`Ошибка автопарсинга: ${error.response?.data?.error || error.message}`, 'error')
    } finally {
      setAutoLoading(false)
    }
  }

  const handleClear = () => {
    setUrl('')
    setResults([])
  }

  const handleCompare = async () => {
    if (!ourUrl.trim() || !competitorUrl.trim()) {
      showSnackbar('Введите оба URL для сравнения', 'warning')
      return
    }

    if (!ourUrl.startsWith('http') || !competitorUrl.startsWith('http')) {
      showSnackbar('URL должны начинаться с http:// или https://', 'warning')
      return
    }

    setCompareLoading(true)
    setComparisonResult(null)
    try {
      const response = await api.parseCompare(ourUrl, competitorUrl)
      setComparisonResult(response.data)
      showSnackbar('Сравнительный анализ завершён!', 'success')
    } catch (error) {
      showSnackbar(`Ошибка сравнения: ${error.response?.data?.error || error.message}`, 'error')
    } finally {
      setCompareLoading(false)
    }
  }

  const handleClearComparison = () => {
    setOurUrl('')
    setCompetitorUrl('')
    setComparisonResult(null)
  }

  return (
    <Box>
      <Typography variant="h5" gutterBottom sx={{ color: 'primary.main', fontWeight: 700 }}>
        🕷️ Парсинг конкурентов
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
        Автоматический сбор данных с сайтов конкурентов с помощью Selenium
      </Typography>

      <Grid container spacing={3}>
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Парсинг одного URL
              </Typography>
              <Box sx={{ display: 'flex', gap: 2, mb: 2 }}>
                <TextField
                  fullWidth
                  value={url}
                  onChange={(e) => setUrl(e.target.value)}
                  placeholder="https://example.com"
                  variant="outlined"
                  disabled={loading || autoLoading}
                />
                <Button
                  variant="contained"
                  onClick={handleParseUrl}
                  disabled={loading || autoLoading}
                  startIcon={loading ? <CircularProgress size={20} /> : <SendIcon />}
                  sx={{ minWidth: 150 }}
                >
                  {loading ? 'Парсинг...' : 'Парсить'}
                </Button>
              </Box>

              <Divider sx={{ my: 2 }} />

              <Typography variant="h6" gutterBottom>
                Автоматический парсинг конкурентов
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                Парсинг настроенных URL из конфигурации: dzen.ru, vc.ru, habr.com
              </Typography>
              <Box sx={{ display: 'flex', gap: 2 }}>
                <Button
                  variant="contained"
                  color="warning"
                  onClick={handleAutoParse}
                  disabled={loading || autoLoading}
                  startIcon={autoLoading ? <CircularProgress size={20} /> : <RocketIcon />}
                  sx={{ minWidth: 250 }}
                >
                  {autoLoading ? 'Парсинг...' : '🚀 Автопарсинг всех конкурентов'}
                </Button>
                <Button
                  variant="outlined"
                  onClick={handleClear}
                  disabled={loading || autoLoading}
                >
                  Очистить результаты
                </Button>
              </Box>

              {autoLoading && (
                <Alert severity="info" sx={{ mt: 2 }}>
                  Автопарсинг может занять 2-5 минут. Пожалуйста, подождите...
                </Alert>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Comparison Section */}
        <Grid item xs={12}>
          <Card sx={{ bgcolor: 'primary.dark' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ color: 'primary.light' }}>
                ⚔️ Сравнительный анализ с конкурентом
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                Введите URL вашего сайта и сайта конкурента для детального AI-сравнения
              </Typography>

              <Grid container spacing={2}>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    label="🏢 Наш сайт"
                    value={ourUrl}
                    onChange={(e) => setOurUrl(e.target.value)}
                    placeholder="https://our-company.com"
                    variant="outlined"
                    disabled={compareLoading}
                  />
                </Grid>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    label="🎯 Сайт конкурента"
                    value={competitorUrl}
                    onChange={(e) => setCompetitorUrl(e.target.value)}
                    placeholder="https://competitor.com"
                    variant="outlined"
                    disabled={compareLoading}
                  />
                </Grid>
              </Grid>

              <Box sx={{ display: 'flex', gap: 2, mt: 2 }}>
                <Button
                  variant="contained"
                  color="secondary"
                  onClick={handleCompare}
                  disabled={compareLoading}
                  startIcon={compareLoading ? <CircularProgress size={20} /> : <>⚔️</>}
                  sx={{ minWidth: 200 }}
                >
                  {compareLoading ? 'Сравниваем...' : 'Сравнить'}
                </Button>
                <Button
                  variant="outlined"
                  onClick={handleClearComparison}
                  disabled={compareLoading}
                >
                  Очистить
                </Button>
              </Box>

              {compareLoading && (
                <Alert severity="info" sx={{ mt: 2 }}>
                  Сравнение может занять 1-3 минуты. Парсим оба сайта и проводим AI-анализ...
                </Alert>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Comparison Results */}
        {comparisonResult && (
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography variant="h5" gutterBottom sx={{ color: 'secondary.main', mb: 3 }}>
                  ⚔️ Результаты сравнительного анализа
                </Typography>

                {comparisonResult.comparison && !comparisonResult.comparison.error && (
                  <>
                    {/* Our Advantages */}
                    {comparisonResult.comparison.our_advantages && (
                      <Card sx={{ mb: 2, bgcolor: 'success.dark' }}>
                        <CardContent>
                          <Typography variant="h6" gutterBottom>
                            ✅ Наши преимущества
                          </Typography>
                          <Box component="ul" sx={{ pl: 2 }}>
                            {comparisonResult.comparison.our_advantages.map((adv, i) => (
                              <Typography component="li" key={i} variant="body2" sx={{ mb: 0.5 }}>
                                {adv}
                              </Typography>
                            ))}
                          </Box>
                        </CardContent>
                      </Card>
                    )}

                    {/* Competitor Advantages */}
                    {comparisonResult.comparison.competitor_advantages && (
                      <Card sx={{ mb: 2, bgcolor: 'error.dark' }}>
                        <CardContent>
                          <Typography variant="h6" gutterBottom>
                            ⚠️ Преимущества конкурента
                          </Typography>
                          <Box component="ul" sx={{ pl: 2 }}>
                            {comparisonResult.comparison.competitor_advantages.map((adv, i) => (
                              <Typography component="li" key={i} variant="body2" sx={{ mb: 0.5 }}>
                                {adv}
                              </Typography>
                            ))}
                          </Box>
                        </CardContent>
                      </Card>
                    )}

                    {/* Key Differences */}
                    {comparisonResult.comparison.key_differences && (
                      <Card sx={{ mb: 2, bgcolor: 'info.dark' }}>
                        <CardContent>
                          <Typography variant="h6" gutterBottom>
                            🔍 Ключевые различия
                          </Typography>
                          <Box component="ul" sx={{ pl: 2 }}>
                            {comparisonResult.comparison.key_differences.map((diff, i) => (
                              <Typography component="li" key={i} variant="body2" sx={{ mb: 0.5 }}>
                                {diff}
                              </Typography>
                            ))}
                          </Box>
                        </CardContent>
                      </Card>
                    )}

                    {/* Visual Comparison */}
                    {comparisonResult.comparison.visual_comparison && (
                      <Card sx={{ mb: 2, bgcolor: 'background.default' }}>
                        <CardContent>
                          <Typography variant="h6" gutterBottom>
                            🎨 Визуальное сравнение
                          </Typography>
                          <Grid container spacing={2}>
                            <Grid item xs={6}>
                              <Box sx={{ textAlign: 'center', p: 2, bgcolor: 'primary.dark', borderRadius: 1 }}>
                                <Typography variant="h4" color="primary.light">
                                  {comparisonResult.comparison.visual_comparison.our_average?.toFixed(1)}/10
                                </Typography>
                                <Typography variant="body2" color="text.secondary">
                                  Наш дизайн
                                </Typography>
                              </Box>
                            </Grid>
                            <Grid item xs={6}>
                              <Box sx={{ textAlign: 'center', p: 2, bgcolor: 'secondary.dark', borderRadius: 1 }}>
                                <Typography variant="h4" color="secondary.light">
                                  {comparisonResult.comparison.visual_comparison.competitor_average?.toFixed(1)}/10
                                </Typography>
                                <Typography variant="body2" color="text.secondary">
                                  Дизайн конкурента
                                </Typography>
                              </Box>
                            </Grid>
                          </Grid>
                        </CardContent>
                      </Card>
                    )}

                    {/* Recommendations */}
                    {comparisonResult.comparison.recommendations && (
                      <Card sx={{ mb: 2, bgcolor: 'warning.dark' }}>
                        <CardContent>
                          <Typography variant="h6" gutterBottom>
                            💡 Рекомендации для нас
                          </Typography>
                          <Box component="ul" sx={{ pl: 2 }}>
                            {comparisonResult.comparison.recommendations.map((rec, i) => (
                              <Typography component="li" key={i} variant="body2" sx={{ mb: 0.5 }}>
                                {rec}
                              </Typography>
                            ))}
                          </Box>
                        </CardContent>
                      </Card>
                    )}

                    {/* Opportunities */}
                    {comparisonResult.comparison.opportunities && (
                      <Card sx={{ mb: 2, bgcolor: 'success.dark' }}>
                        <CardContent>
                          <Typography variant="h6" gutterBottom>
                            🚀 Возможности для роста
                          </Typography>
                          <Box component="ul" sx={{ pl: 2 }}>
                            {comparisonResult.comparison.opportunities.map((opp, i) => (
                              <Typography component="li" key={i} variant="body2" sx={{ mb: 0.5 }}>
                                {opp}
                              </Typography>
                            ))}
                          </Box>
                        </CardContent>
                      </Card>
                    )}

                    {/* Threats */}
                    {comparisonResult.comparison.threats && (
                      <Card sx={{ mb: 2, bgcolor: 'error.dark' }}>
                        <CardContent>
                          <Typography variant="h6" gutterBottom>
                            ⚡ Угрозы
                          </Typography>
                          <Box component="ul" sx={{ pl: 2 }}>
                            {comparisonResult.comparison.threats.map((threat, i) => (
                              <Typography component="li" key={i} variant="body2" sx={{ mb: 0.5 }}>
                                {threat}
                              </Typography>
                            ))}
                          </Box>
                        </CardContent>
                      </Card>
                    )}

                    {/* Overall Verdict */}
                    {comparisonResult.comparison.overall_verdict && (
                      <Card sx={{ bgcolor: 'primary.dark' }}>
                        <CardContent>
                          <Typography variant="h6" gutterBottom>
                            🎯 Общий вывод
                          </Typography>
                          <Typography variant="body1">
                            {comparisonResult.comparison.overall_verdict}
                          </Typography>
                        </CardContent>
                      </Card>
                    )}
                  </>
                )}

                {comparisonResult.comparison?.error && (
                  <Alert severity="error">
                    {comparisonResult.comparison.error}
                  </Alert>
                )}
              </CardContent>
            </Card>
          </Grid>
        )}

        <Grid item xs={12}>
          {results.length > 0 && (
            <Box>
              <Typography variant="h6" gutterBottom>
                Результаты парсинга ({results.length})
              </Typography>
              {results.map((result, index) => (
                <Card key={index} sx={{ mb: 2 }}>
                  <CardContent>
                    {result.success ? (
                      <>
                        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
                          <Typography variant="h6" sx={{ color: 'primary.main' }}>
                            {result.title || 'Без названия'}
                          </Typography>
                          <Chip label="Успешно" color="success" size="small" />
                        </Box>

                        <Typography variant="body2" color="text.secondary" gutterBottom>
                          <strong>URL:</strong> {result.url}
                        </Typography>

                        {result.description && (
                          <Typography variant="body2" color="text.secondary" gutterBottom>
                            <strong>Описание:</strong> {result.description}
                          </Typography>
                        )}

                        {result.keywords && result.keywords.length > 0 && (
                          <Box sx={{ my: 1 }}>
                            <Typography variant="body2" gutterBottom>
                              <strong>Ключевые слова:</strong>
                            </Typography>
                            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                              {result.keywords.map((keyword, i) => (
                                <Chip key={i} label={keyword} size="small" variant="outlined" />
                              ))}
                            </Box>
                          </Box>
                        )}

                        {result.tech_stack && result.tech_stack.length > 0 && (
                          <Box sx={{ my: 1 }}>
                            <Typography variant="body2" gutterBottom>
                              <strong>Технологический стек:</strong>
                            </Typography>
                            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                              {result.tech_stack.map((tech, i) => (
                                <Chip key={i} label={tech} size="small" color="primary" />
                              ))}
                            </Box>
                          </Box>
                        )}

                        {result.screenshot_path && (
                          <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                            <strong>Скриншот:</strong> {result.screenshot_path}
                          </Typography>
                        )}

                        {result.headings && result.headings.length > 0 && (
                          <Box sx={{ mt: 2 }}>
                            <Typography variant="body2" gutterBottom>
                              <strong>Заголовки страницы:</strong>
                            </Typography>
                            <Box component="ul" sx={{ pl: 2, my: 1 }}>
                              {result.headings.slice(0, 5).map((heading, i) => (
                                <Typography component="li" key={i} variant="body2" color="text.secondary" sx={{ mb: 0.5 }}>
                                  {heading}
                                </Typography>
                              ))}
                              {result.headings.length > 5 && (
                                <Typography variant="caption" color="text.secondary">
                                  ... и ещё {result.headings.length - 5} заголовков
                                </Typography>
                              )}
                            </Box>
                          </Box>
                        )}

                        <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mt: 1 }}>
                          Время парсинга: {new Date(result.timestamp).toLocaleString('ru-RU')}
                        </Typography>

                        {/* AI Analysis Section */}
                        {result.ai_analysis && (
                          <>
                            <Divider sx={{ my: 2 }} />
                            <Typography variant="h6" sx={{ color: 'secondary.main', mb: 2 }}>
                              🤖 AI-Анализ и Рекомендации
                            </Typography>

                            {/* Content Analysis */}
                            {result.ai_analysis.content_analysis && (
                              <Card sx={{ mb: 2, bgcolor: 'background.default' }}>
                                <CardContent>
                                  <Typography variant="subtitle1" gutterBottom fontWeight={600}>
                                    📝 Анализ контента
                                  </Typography>

                                  {result.ai_analysis.content_analysis.main_topics && (
                                    <Box sx={{ mb: 2 }}>
                                      <Typography variant="body2" fontWeight={500}>Основные темы:</Typography>
                                      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5, mt: 0.5 }}>
                                        {result.ai_analysis.content_analysis.main_topics.map((topic, i) => (
                                          <Chip key={i} label={topic} size="small" color="info" />
                                        ))}
                                      </Box>
                                    </Box>
                                  )}

                                  {result.ai_analysis.content_analysis.target_audience && (
                                    <Typography variant="body2" sx={{ mb: 1 }}>
                                      <strong>Целевая аудитория:</strong> {result.ai_analysis.content_analysis.target_audience}
                                    </Typography>
                                  )}

                                  {result.ai_analysis.content_analysis.strengths && (
                                    <Box sx={{ mb: 1 }}>
                                      <Typography variant="body2" fontWeight={500} color="success.main">
                                        ✅ Сильные стороны:
                                      </Typography>
                                      <Box component="ul" sx={{ pl: 2, my: 0.5 }}>
                                        {result.ai_analysis.content_analysis.strengths.map((strength, i) => (
                                          <Typography component="li" key={i} variant="body2" sx={{ mb: 0.5 }}>
                                            {strength}
                                          </Typography>
                                        ))}
                                      </Box>
                                    </Box>
                                  )}

                                  {result.ai_analysis.content_analysis.weaknesses && (
                                    <Box sx={{ mb: 1 }}>
                                      <Typography variant="body2" fontWeight={500} color="warning.main">
                                        ⚠️ Слабые стороны:
                                      </Typography>
                                      <Box component="ul" sx={{ pl: 2, my: 0.5 }}>
                                        {result.ai_analysis.content_analysis.weaknesses.map((weakness, i) => (
                                          <Typography component="li" key={i} variant="body2" sx={{ mb: 0.5 }}>
                                            {weakness}
                                          </Typography>
                                        ))}
                                      </Box>
                                    </Box>
                                  )}

                                  {result.ai_analysis.content_analysis.recommendations && (
                                    <Box>
                                      <Typography variant="body2" fontWeight={500} color="primary.main">
                                        💡 Рекомендации:
                                      </Typography>
                                      <Box component="ul" sx={{ pl: 2, my: 0.5 }}>
                                        {result.ai_analysis.content_analysis.recommendations.map((rec, i) => (
                                          <Typography component="li" key={i} variant="body2" sx={{ mb: 0.5 }}>
                                            {rec}
                                          </Typography>
                                        ))}
                                      </Box>
                                    </Box>
                                  )}
                                </CardContent>
                              </Card>
                            )}

                            {/* Visual Analysis */}
                            {result.ai_analysis.visual_analysis && !result.ai_analysis.visual_analysis.error && (
                              <Card sx={{ mb: 2, bgcolor: 'background.default' }}>
                                <CardContent>
                                  <Typography variant="subtitle1" gutterBottom fontWeight={600}>
                                    🎨 Визуальный анализ
                                  </Typography>

                                  <Grid container spacing={2} sx={{ mb: 2 }}>
                                    {Object.entries({
                                      'design_score': 'Дизайн',
                                      'visual_style_score': 'Стиль',
                                      'typography_score': 'Типографика',
                                      'color_palette_score': 'Цвета',
                                      'composition_score': 'Композиция',
                                      'animation_potential': 'Анимация',
                                      'brand_consistency': 'Бренд',
                                      'emotional_impact': 'Эмоции'
                                    }).map(([key, label]) => 
                                      result.ai_analysis.visual_analysis[key] !== undefined && (
                                        <Grid item xs={6} sm={3} key={key}>
                                          <Box sx={{ textAlign: 'center', p: 1, bgcolor: 'background.paper', borderRadius: 1 }}>
                                            <Typography variant="h5" color="primary">
                                              {result.ai_analysis.visual_analysis[key]}/10
                                            </Typography>
                                            <Typography variant="caption" color="text.secondary">
                                              {label}
                                            </Typography>
                                          </Box>
                                        </Grid>
                                      )
                                    )}
                                  </Grid>

                                  {result.ai_analysis.visual_analysis.overall_analysis && (
                                    <Typography variant="body2" sx={{ mb: 2 }}>
                                      <strong>Общий вывод:</strong> {result.ai_analysis.visual_analysis.overall_analysis}
                                    </Typography>
                                  )}

                                  {result.ai_analysis.visual_analysis.creative_improvements && (
                                    <Box>
                                      <Typography variant="body2" fontWeight={500} color="primary.main">
                                        💡 Креативные улучшения:
                                      </Typography>
                                      <Box component="ul" sx={{ pl: 2, my: 0.5 }}>
                                        {result.ai_analysis.visual_analysis.creative_improvements.map((imp, i) => (
                                          <Typography component="li" key={i} variant="body2" sx={{ mb: 0.5 }}>
                                            {imp}
                                          </Typography>
                                        ))}
                                      </Box>
                                    </Box>
                                  )}
                                </CardContent>
                              </Card>
                            )}

                            {/* Competitive Insights */}
                            {result.ai_analysis.competitive_insights && (
                              <Card sx={{ bgcolor: 'background.default' }}>
                                <CardContent>
                                  <Typography variant="subtitle1" gutterBottom fontWeight={600}>
                                    🎯 Конкурентные инсайты
                                  </Typography>
                                  {result.ai_analysis.competitive_insights.summary && 
                                    result.ai_analysis.competitive_insights.summary.length > 0 && (
                                    <Box component="ul" sx={{ pl: 2, my: 1 }}>
                                      {result.ai_analysis.competitive_insights.summary.map((insight, i) => (
                                        <Typography component="li" key={i} variant="body2" sx={{ mb: 0.5 }}>
                                          {insight}
                                        </Typography>
                                      ))}
                                    </Box>
                                  )}
                                </CardContent>
                              </Card>
                            )}
                          </>
                        )}
                      </>
                    ) : (
                      <>
                        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
                          <Typography variant="h6">{result.url}</Typography>
                          <Chip label="Ошибка" color="error" size="small" />
                        </Box>
                        <Alert severity="error">
                          {result.error || 'Не удалось выполнить парсинг'}
                        </Alert>
                      </>
                    )}
                  </CardContent>
                </Card>
              ))}
            </Box>
          )}

          {results.length === 0 && !loading && !autoLoading && (
            <Card sx={{ py: 4 }}>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h6" color="text.secondary">
                  Результаты парсинга появятся здесь
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                  Введите URL или запустите автопарсинг
                </Typography>
              </CardContent>
            </Card>
          )}
        </Grid>
      </Grid>
    </Box>
  )
}

