import { useState, useEffect } from 'react'
import {
  Box,
  Button,
  Card,
  CardContent,
  Typography,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  IconButton,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
} from '@mui/material'
import {
  Refresh as RefreshIcon,
  Delete as DeleteIcon,
  DeleteSweep as DeleteAllIcon,
} from '@mui/icons-material'
import { api } from '../../services/api'

export default function HistoryTab({ showSnackbar }) {
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(false)
  const [filter, setFilter] = useState('all')
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
  const [selectedEntry, setSelectedEntry] = useState(null)

  useEffect(() => {
    loadHistory()
  }, [filter])

  const loadHistory = async () => {
    setLoading(true)
    try {
      const filterType = filter === 'all' ? null : filter
      const response = await api.getHistory(filterType)
      setHistory(response.data.entries || [])
    } catch (error) {
      showSnackbar(`Ошибка загрузки истории: ${error.message}`, 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async () => {
    if (!selectedEntry) return

    try {
      await api.deleteHistory(selectedEntry.id)
      showSnackbar('Запись удалена', 'success')
      loadHistory()
    } catch (error) {
      showSnackbar(`Ошибка удаления: ${error.message}`, 'error')
    } finally {
      setDeleteDialogOpen(false)
      setSelectedEntry(null)
    }
  }

  const openDeleteDialog = (entry) => {
    setSelectedEntry(entry)
    setDeleteDialogOpen(true)
  }

  const getTypeLabel = (type) => {
    const labels = {
      text_analysis: { label: 'Анализ текста', color: 'primary', icon: '📝' },
      image_analysis: { label: 'Анализ изображений', color: 'secondary', icon: '🖼️' },
      parser: { label: 'Парсинг', color: 'success', icon: '🕷️' },
    }
    return labels[type] || { label: type, color: 'default', icon: '📄' }
  }

  const getPreview = (entry) => {
    const { type, data } = entry

    if (type === 'text_analysis') {
      const content = data?.content || ''
      return content.substring(0, 80) + (content.length > 80 ? '...' : '')
    }

    if (type === 'image_analysis') {
      const scores = [
        data?.design_score,
        data?.visual_style_score,
        data?.typography_score,
        data?.color_palette_score,
        data?.composition_score,
        data?.animation_potential,
        data?.brand_consistency,
        data?.emotional_impact,
      ].filter(s => s !== undefined)
      
      if (scores.length > 0) {
        const avg = (scores.reduce((a, b) => a + b, 0) / scores.length).toFixed(1)
        return `Средняя оценка: ${avg}/10`
      }
      return 'Анализ изображения'
    }

    if (type === 'parser') {
      const url = data?.url || ''
      const title = data?.title || ''
      return title ? `${title} (${url})` : url
    }

    return 'Нет данных'
  }

  const formatDate = (timestamp) => {
    try {
      const date = new Date(timestamp)
      return date.toLocaleString('ru-RU', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
      })
    } catch {
      return timestamp
    }
  }

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Box>
          <Typography variant="h5" sx={{ color: 'primary.main', fontWeight: 700 }}>
            📊 История анализов
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Всего записей: {history.length}
          </Typography>
        </Box>

        <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
          <FormControl size="small" sx={{ minWidth: 200 }}>
            <InputLabel>Фильтр</InputLabel>
            <Select value={filter} label="Фильтр" onChange={(e) => setFilter(e.target.value)}>
              <MenuItem value="all">Все</MenuItem>
              <MenuItem value="text_analysis">Анализ текста</MenuItem>
              <MenuItem value="image_analysis">Анализ изображений</MenuItem>
              <MenuItem value="parser">Парсинг</MenuItem>
            </Select>
          </FormControl>

          <Button
            variant="outlined"
            startIcon={<RefreshIcon />}
            onClick={loadHistory}
            disabled={loading}
          >
            Обновить
          </Button>
        </Box>
      </Box>

      <Card>
        <CardContent sx={{ p: 0 }}>
          <TableContainer component={Paper} elevation={0}>
            <Table>
              <TableHead>
                <TableRow sx={{ bgcolor: 'background.default' }}>
                  <TableCell>Тип</TableCell>
                  <TableCell>Дата/Время</TableCell>
                  <TableCell>Превью</TableCell>
                  <TableCell align="center">Действия</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {history.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={4} align="center" sx={{ py: 4 }}>
                      <Typography color="text.secondary">
                        {loading ? 'Загрузка...' : 'История пуста'}
                      </Typography>
                    </TableCell>
                  </TableRow>
                ) : (
                  history.map((entry) => {
                    const typeInfo = getTypeLabel(entry.type)
                    return (
                      <TableRow key={entry.id} hover>
                        <TableCell>
                          <Chip
                            label={`${typeInfo.icon} ${typeInfo.label}`}
                            color={typeInfo.color}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>
                          <Typography variant="body2">
                            {formatDate(entry.timestamp)}
                          </Typography>
                        </TableCell>
                        <TableCell>
                          <Typography
                            variant="body2"
                            color="text.secondary"
                            sx={{
                              maxWidth: 400,
                              overflow: 'hidden',
                              textOverflow: 'ellipsis',
                              whiteSpace: 'nowrap',
                            }}
                          >
                            {getPreview(entry)}
                          </Typography>
                        </TableCell>
                        <TableCell align="center">
                          <IconButton
                            size="small"
                            color="error"
                            onClick={() => openDeleteDialog(entry)}
                          >
                            <DeleteIcon />
                          </IconButton>
                        </TableCell>
                      </TableRow>
                    )
                  })
                )}
              </TableBody>
            </Table>
          </TableContainer>
        </CardContent>
      </Card>

      {/* Delete Confirmation Dialog */}
      <Dialog open={deleteDialogOpen} onClose={() => setDeleteDialogOpen(false)}>
        <DialogTitle>Подтверждение удаления</DialogTitle>
        <DialogContent>
          <Typography>Вы уверены, что хотите удалить эту запись из истории?</Typography>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDeleteDialogOpen(false)}>Отмена</Button>
          <Button onClick={handleDelete} color="error" variant="contained">
            Удалить
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  )
}

