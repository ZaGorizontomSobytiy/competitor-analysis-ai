import { useState, useEffect } from 'react'
import {
  Box,
  Container,
  AppBar,
  Toolbar,
  Typography,
  Alert,
  Snackbar,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Drawer,
} from '@mui/material'
import {
  TextFields as TextIcon,
  Image as ImageIcon,
  TravelExplore as ParserIcon,
  History as HistoryIcon,
} from '@mui/icons-material'

import TextAnalysisTab from './components/TextAnalysis/TextAnalysisTab'
import ImageAnalysisTab from './components/ImageAnalysis/ImageAnalysisTab'
import ParserTab from './components/Parser/ParserTab'
import HistoryTab from './components/History/HistoryTab'
import { api } from './services/api'

function TabPanel({ children, value, index }) {
  return (
    <div role="tabpanel" hidden={value !== index}>
      {value === index && <Box sx={{ py: 3 }}>{children}</Box>}
    </div>
  )
}

function App() {
  const [tabValue, setTabValue] = useState(0)
  const [backendStatus, setBackendStatus] = useState('checking')
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'info' })

  // Проверка подключения к Backend
  useEffect(() => {
    const checkBackend = async () => {
      try {
        await api.healthCheck()
        setBackendStatus('connected')
      } catch (error) {
        setBackendStatus('disconnected')
      }
    }

    checkBackend()
    const interval = setInterval(checkBackend, 10000) // Проверка каждые 10 сек

    return () => clearInterval(interval)
  }, [])

  const handleTabChange = (newValue) => {
    setTabValue(newValue)
  }

  const menuItems = [
    { icon: <TextIcon />, label: 'Анализ текста', index: 0 },
    { icon: <ImageIcon />, label: 'Анализ изображений', index: 1 },
    { icon: <ParserIcon />, label: 'Парсер', index: 2 },
    { icon: <HistoryIcon />, label: 'История', index: 3 },
  ]

  const drawerWidth = 260

  const showSnackbar = (message, severity = 'info') => {
    setSnackbar({ open: true, message, severity })
  }

  const handleCloseSnackbar = () => {
    setSnackbar({ ...snackbar, open: false })
  }

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh' }}>
      {/* Sidebar Menu */}
      <Drawer
        variant="permanent"
        sx={{
          width: drawerWidth,
          flexShrink: 0,
          '& .MuiDrawer-paper': {
            width: drawerWidth,
            boxSizing: 'border-box',
            bgcolor: 'background.paper',
            borderRight: 1,
            borderColor: 'divider',
          },
        }}
      >
        {/* Logo / Title */}
        <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
          <Typography variant="h6" sx={{ color: 'primary.main', fontWeight: 700 }}>
            🚀 Competitor
          </Typography>
          <Typography variant="h6" sx={{ color: 'primary.main', fontWeight: 700, mt: -0.5 }}>
            Monitor
          </Typography>
          <Typography variant="caption" color="text.secondary">
            AI-powered анализ
          </Typography>
        </Box>

        {/* Status Indicator */}
        <Box sx={{ px: 2, py: 1.5, borderBottom: 1, borderColor: 'divider' }}>
          <Box
            sx={{
              display: 'flex',
              alignItems: 'center',
              gap: 1,
              px: 1.5,
              py: 1,
              borderRadius: 1,
              bgcolor: backendStatus === 'connected' ? 'success.dark' : 'error.dark',
            }}
          >
            <Box
              sx={{
                width: 8,
                height: 8,
                borderRadius: '50%',
                bgcolor: backendStatus === 'connected' ? 'success.light' : 'error.light',
              }}
            />
            <Typography variant="caption" sx={{ fontWeight: 600 }}>
              {backendStatus === 'connected' ? 'Подключено' : 'Недоступен'}
            </Typography>
          </Box>
        </Box>

        {/* Navigation Menu */}
        <List sx={{ flex: 1, pt: 2 }}>
          {menuItems.map((item) => (
            <ListItem key={item.index} disablePadding sx={{ mb: 0.5 }}>
              <ListItemButton
                selected={tabValue === item.index}
                onClick={() => handleTabChange(item.index)}
                sx={{
                  mx: 1,
                  borderRadius: 1,
                  '&.Mui-selected': {
                    bgcolor: 'primary.main',
                    '&:hover': {
                      bgcolor: 'primary.dark',
                    },
                  },
                }}
              >
                <ListItemIcon sx={{ color: tabValue === item.index ? 'primary.contrastText' : 'text.secondary' }}>
                  {item.icon}
                </ListItemIcon>
                <ListItemText 
                  primary={item.label}
                  primaryTypographyProps={{
                    fontSize: '0.95rem',
                    fontWeight: tabValue === item.index ? 600 : 400,
                    color: tabValue === item.index ? 'primary.contrastText' : 'text.primary',
                  }}
                />
              </ListItemButton>
            </ListItem>
          ))}
        </List>

        {/* Footer in Sidebar */}
        <Box sx={{ p: 2, borderTop: 1, borderColor: 'divider' }}>
          <Typography variant="caption" color="text.secondary" align="center" display="block">
            © 2023 Web Edition
          </Typography>
        </Box>
      </Drawer>

      {/* Main Content Area */}
      <Box sx={{ flexGrow: 1, display: 'flex', flexDirection: 'column' }}>
        {/* Header */}
        <AppBar position="static" sx={{ bgcolor: 'background.paper', boxShadow: 1 }}>
          <Toolbar>
            <Typography variant="h6" sx={{ color: 'primary.main', fontWeight: 600 }}>
              {menuItems[tabValue].label}
            </Typography>
          </Toolbar>
        </AppBar>

        {/* Content */}
        <Box sx={{ flex: 1, overflow: 'auto' }}>
          <Container maxWidth="xl" sx={{ py: 3 }}>
            <TabPanel value={tabValue} index={0}>
              <TextAnalysisTab showSnackbar={showSnackbar} />
            </TabPanel>
            <TabPanel value={tabValue} index={1}>
              <ImageAnalysisTab showSnackbar={showSnackbar} />
            </TabPanel>
            <TabPanel value={tabValue} index={2}>
              <ParserTab showSnackbar={showSnackbar} />
            </TabPanel>
            <TabPanel value={tabValue} index={3}>
              <HistoryTab showSnackbar={showSnackbar} />
            </TabPanel>
          </Container>
        </Box>
      </Box>

      {/* Snackbar для уведомлений */}
      <Snackbar
        open={snackbar.open}
        autoHideDuration={6000}
        onClose={handleCloseSnackbar}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
      >
        <Alert onClose={handleCloseSnackbar} severity={snackbar.severity} sx={{ width: '100%' }}>
          {snackbar.message}
        </Alert>
      </Snackbar>

    </Box>
  )
}

export default App

