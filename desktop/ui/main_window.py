"""Main window for desktop application."""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget,
    QMessageBox, QStatusBar, QLabel, QPushButton, QFrame
)
from PyQt6.QtCore import Qt, QTimer, QSize
from PyQt6.QtGui import QIcon, QFont

from desktop.services import APIClient
from desktop.ui.tabs import TextAnalysisTab, ImageAnalysisTab, ParserTab, HistoryTab


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        """Initialize main window."""
        super().__init__()
        
        # API client
        self.api_client = APIClient()
        
        self.setup_ui()
        self.check_backend_connection()
    
    def setup_ui(self):
        """Setup UI components."""
        self.setWindowTitle("Competitor Monitor - Desktop Edition")
        self.setMinimumSize(1200, 800)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main horizontal layout (sidebar + content)
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        central_widget.setLayout(main_layout)
        
        # === SIDEBAR ===
        sidebar = QFrame()
        sidebar.setFixedWidth(260)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #2d2d2d;
                border-right: 1px solid #555555;
            }
        """)
        
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)
        sidebar.setLayout(sidebar_layout)
        
        # Logo/Title
        title_widget = QWidget()
        title_widget.setStyleSheet("""
            QWidget {
                background-color: #1e1e1e;
                border-bottom: 1px solid #555555;
                padding: 20px;
            }
        """)
        title_layout = QVBoxLayout()
        title_widget.setLayout(title_layout)
        
        title_label = QLabel("🚀 Competitor")
        title_label2 = QLabel("Monitor")
        subtitle_label = QLabel("AI-powered анализ")
        
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        
        subtitle_font = QFont()
        subtitle_font.setPointSize(9)
        
        title_label.setFont(title_font)
        title_label2.setFont(title_font)
        subtitle_label.setFont(subtitle_font)
        
        title_label.setStyleSheet("color: #14ffec; margin: 0;")
        title_label2.setStyleSheet("color: #14ffec; margin: 0; margin-top: -5px;")
        subtitle_label.setStyleSheet("color: #888888; margin-top: 5px;")
        
        title_layout.addWidget(title_label)
        title_layout.addWidget(title_label2)
        title_layout.addWidget(subtitle_label)
        
        sidebar_layout.addWidget(title_widget)
        
        # Navigation buttons
        self.nav_buttons = []
        
        button_data = [
            ("📝 Анализ текста", 0),
            ("🖼️ Анализ изображений", 1),
            ("🕷️ Парсер", 2),
            ("📊 История", 3)
        ]
        
        for text, index in button_data:
            btn = QPushButton(text)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setCheckable(True)
            btn.setMinimumHeight(50)
            btn.clicked.connect(lambda checked, idx=index: self.switch_tab(idx))
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #2d2d2d;
                    color: #cccccc;
                    border: none;
                    text-align: left;
                    padding-left: 20px;
                    font-size: 13px;
                }
                QPushButton:hover {
                    background-color: #3d3d3d;
                }
                QPushButton:checked {
                    background-color: #0d7377;
                    color: white;
                    font-weight: bold;
                }
            """)
            self.nav_buttons.append(btn)
            sidebar_layout.addWidget(btn)
        
        # Set first button as selected
        self.nav_buttons[0].setChecked(True)
        
        # Spacer
        sidebar_layout.addStretch()
        
        # Footer in sidebar
        footer = QLabel("© 2023 Desktop Edition")
        footer.setStyleSheet("""
            QLabel {
                color: #666666;
                font-size: 10px;
                padding: 15px;
                border-top: 1px solid #555555;
            }
        """)
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(footer)
        
        main_layout.addWidget(sidebar)
        
        # === CONTENT AREA ===
        content_widget = QWidget()
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_widget.setLayout(content_layout)
        
        # Stacked widget for switching between tabs
        self.stack = QStackedWidget()
        
        # Add tabs
        self.text_tab = TextAnalysisTab(self.api_client)
        self.image_tab = ImageAnalysisTab(self.api_client)
        self.parser_tab = ParserTab(self.api_client)
        self.history_tab = HistoryTab(self.api_client)
        
        self.stack.addWidget(self.text_tab)
        self.stack.addWidget(self.image_tab)
        self.stack.addWidget(self.parser_tab)
        self.stack.addWidget(self.history_tab)
        
        content_layout.addWidget(self.stack)
        
        main_layout.addWidget(content_widget)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        self.status_label = QLabel("Готов")
        self.status_label.setStyleSheet("color: #14ffec; padding: 5px;")
        self.status_bar.addPermanentWidget(self.status_label)
        
        # Apply dark theme
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
            }
            QWidget {
                background-color: #1e1e1e;
                color: #cccccc;
            }
            QMessageBox {
                background-color: #2d2d2d;
            }
        """)
    
    def switch_tab(self, index):
        """Switch to selected tab."""
        self.stack.setCurrentIndex(index)
        
        # Update button states
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)
    
    def check_backend_connection(self):
        """Check connection to backend API."""
        if self.api_client.health_check():
            self.status_label.setText("✅ Подключено к backend")
            self.status_label.setStyleSheet("color: #14ffec; padding: 5px;")
        else:
            self.status_label.setText("❌ Backend недоступен")
            self.status_label.setStyleSheet("color: #e71d36; padding: 5px;")
            
            QMessageBox.warning(
                self,
                "Backend недоступен",
                "Не удалось подключиться к backend API.\n\n"
                "Убедитесь, что backend запущен:\n"
                "python backend/app.py\n\n"
                "По умолчанию: http://127.0.0.1:5000"
            )
            
            # Retry connection every 5 seconds
            QTimer.singleShot(5000, self.check_backend_connection)
    
    def closeEvent(self, event):
        """Handle window close event."""
        reply = QMessageBox.question(
            self,
            "Выход",
            "Закрыть приложение?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            event.accept()
        else:
            event.ignore()

