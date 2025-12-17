"""Text analysis tab."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
    QPushButton, QLabel, QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal

from desktop.services import APIClient
from desktop.ui.widgets import ResultsView


class AnalysisWorker(QThread):
    """Worker thread for text analysis."""
    
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    
    def __init__(self, api_client: APIClient, content: str):
        super().__init__()
        self.api_client = api_client
        self.content = content
    
    def run(self):
        """Run analysis in background."""
        try:
            result = self.api_client.analyze_text(self.content)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class TextAnalysisTab(QWidget):
    """Tab for text content analysis."""
    
    def __init__(self, api_client: APIClient):
        """Initialize text analysis tab.
        
        Args:
            api_client: API client instance
        """
        super().__init__()
        self.api_client = api_client
        self.worker = None
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI components."""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("📝 Анализ текстового контента")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #0d7377; padding: 10px;")
        layout.addWidget(title)
        
        # Input section
        input_label = QLabel("Введите текст для анализа:")
        input_label.setStyleSheet("font-size: 14px; color: #cccccc;")
        layout.addWidget(input_label)
        
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText(
            "Вставьте текст конкурента для анализа...\n\n"
            "Например:\n"
            "- Описание продукта\n"
            "- Рекламное объявление\n"
            "- Статью или пост\n"
            "- Email рассылку"
        )
        self.text_input.setStyleSheet("""
            QTextEdit {
                background-color: #2d2d2d;
                border: 1px solid #555555;
                border-radius: 5px;
                padding: 10px;
                color: #cccccc;
                font-size: 13px;
                min-height: 200px;
            }
        """)
        layout.addWidget(self.text_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.analyze_button = QPushButton("🔍 Анализировать")
        self.analyze_button.setStyleSheet("""
            QPushButton {
                background-color: #0d7377;
                color: white;
                border: none;
                padding: 10px 30px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #14ffec;
                color: #1e1e1e;
            }
            QPushButton:disabled {
                background-color: #555555;
                color: #888888;
            }
        """)
        self.analyze_button.clicked.connect(self.analyze_text)
        
        self.clear_button = QPushButton("🗑️ Очистить")
        self.clear_button.setStyleSheet("""
            QPushButton {
                background-color: #555555;
                color: white;
                border: none;
                padding: 10px 30px;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #e71d36;
            }
        """)
        self.clear_button.clicked.connect(self.clear_all)
        
        button_layout.addWidget(self.clear_button)
        button_layout.addWidget(self.analyze_button)
        layout.addLayout(button_layout)
        
        # Results view
        results_label = QLabel("Результаты анализа:")
        results_label.setStyleSheet("font-size: 14px; color: #cccccc; margin-top: 10px;")
        layout.addWidget(results_label)
        
        self.results_view = ResultsView()
        layout.addWidget(self.results_view)
        
        self.setLayout(layout)
    
    def analyze_text(self):
        """Analyze text content."""
        content = self.text_input.toPlainText().strip()
        
        if not content:
            QMessageBox.warning(self, "Ошибка", "Введите текст для анализа")
            return
        
        if len(content) < 10:
            QMessageBox.warning(self, "Ошибка", "Текст слишком короткий (минимум 10 символов)")
            return
        
        # Disable button during analysis
        self.analyze_button.setEnabled(False)
        self.analyze_button.setText("⏳ Анализирую...")
        
        # Start analysis in background
        self.worker = AnalysisWorker(self.api_client, content)
        self.worker.finished.connect(self.on_analysis_finished)
        self.worker.error.connect(self.on_analysis_error)
        self.worker.start()
    
    def on_analysis_finished(self, result: dict):
        """Handle analysis completion.
        
        Args:
            result: Analysis result dictionary
        """
        self.analyze_button.setEnabled(True)
        self.analyze_button.setText("🔍 Анализировать")
        
        # Display results
        self.results_view.show_text_analysis(result)
    
    def on_analysis_error(self, error: str):
        """Handle analysis error.
        
        Args:
            error: Error message
        """
        self.analyze_button.setEnabled(True)
        self.analyze_button.setText("🔍 Анализировать")
        
        QMessageBox.critical(self, "Ошибка анализа", f"Не удалось выполнить анализ:\n{error}")
    
    def clear_all(self):
        """Clear all content."""
        self.text_input.clear()
        self.results_view.clear()

