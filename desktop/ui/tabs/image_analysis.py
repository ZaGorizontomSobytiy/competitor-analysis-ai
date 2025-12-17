"""Image analysis tab."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QPixmap

from desktop.services import APIClient
from desktop.ui.widgets import ResultsView, UploadZone


class ImageAnalysisWorker(QThread):
    """Worker thread for image analysis."""
    
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    
    def __init__(self, api_client: APIClient, image_path: str):
        super().__init__()
        self.api_client = api_client
        self.image_path = image_path
    
    def run(self):
        """Run analysis in background."""
        try:
            result = self.api_client.analyze_image(self.image_path)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class ImageAnalysisTab(QWidget):
    """Tab for image analysis with extended creative metrics."""
    
    def __init__(self, api_client: APIClient):
        """Initialize image analysis tab.
        
        Args:
            api_client: API client instance
        """
        super().__init__()
        self.api_client = api_client
        self.current_image_path = None
        self.worker = None
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI components."""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("🖼️ Анализ изображений")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #0d7377; padding: 10px;")
        layout.addWidget(title)
        
        # Description
        desc = QLabel("Загрузите изображение для получения детального креативного анализа с оценками и рекомендациями")
        desc.setStyleSheet("font-size: 13px; color: #888888;")
        desc.setWordWrap(True)
        layout.addWidget(desc)
        
        # Upload zone
        self.upload_zone = UploadZone("Images (*.png *.jpg *.jpeg *.gif *.webp *.bmp)")
        self.upload_zone.file_dropped.connect(self.on_image_selected)
        layout.addWidget(self.upload_zone)
        
        # Image preview
        self.image_preview = QLabel()
        self.image_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_preview.setStyleSheet("""
            QLabel {
                background-color: #2d2d2d;
                border: 1px solid #555555;
                border-radius: 5px;
                padding: 10px;
                min-height: 200px;
            }
        """)
        self.image_preview.hide()
        layout.addWidget(self.image_preview)
        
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
        self.analyze_button.clicked.connect(self.analyze_image)
        self.analyze_button.setEnabled(False)
        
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
        self.clear_button.setEnabled(False)
        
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
    
    def on_image_selected(self, image_path: str):
        """Handle image selection.
        
        Args:
            image_path: Path to selected image
        """
        self.current_image_path = image_path
        
        # Show preview
        pixmap = QPixmap(image_path)
        if not pixmap.isNull():
            # Scale to fit preview
            scaled_pixmap = pixmap.scaled(
                400, 300,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.image_preview.setPixmap(scaled_pixmap)
            self.image_preview.show()
            
            # Enable buttons
            self.analyze_button.setEnabled(True)
            self.clear_button.setEnabled(True)
            
            # Hide upload zone
            self.upload_zone.hide()
        else:
            QMessageBox.warning(self, "Ошибка", "Не удалось загрузить изображение")
    
    def analyze_image(self):
        """Analyze selected image."""
        if not self.current_image_path:
            QMessageBox.warning(self, "Ошибка", "Выберите изображение для анализа")
            return
        
        # Disable button during analysis
        self.analyze_button.setEnabled(False)
        self.analyze_button.setText("⏳ Анализирую...")
        
        # Start analysis in background
        self.worker = ImageAnalysisWorker(self.api_client, self.current_image_path)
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
        self.results_view.show_image_analysis(result)
    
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
        self.current_image_path = None
        self.image_preview.clear()
        self.image_preview.hide()
        self.upload_zone.show()
        self.results_view.clear()
        self.analyze_button.setEnabled(False)
        self.clear_button.setEnabled(False)

