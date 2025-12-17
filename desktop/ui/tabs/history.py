"""History tab for viewing past analyses."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QComboBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal

from desktop.services import APIClient


class HistoryWorker(QThread):
    """Worker thread for loading history."""
    
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    
    def __init__(self, api_client: APIClient, entry_type: str = None):
        super().__init__()
        self.api_client = api_client
        self.entry_type = entry_type
    
    def run(self):
        """Load history in background."""
        try:
            result = self.api_client.get_history(entry_type=self.entry_type)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class HistoryTab(QWidget):
    """Tab for viewing analysis history."""
    
    def __init__(self, api_client: APIClient):
        """Initialize history tab.
        
        Args:
            api_client: API client instance
        """
        super().__init__()
        self.api_client = api_client
        self.worker = None
        self.current_entries = []
        self.setup_ui()
        
        # Load history on init
        self.load_history()
    
    def setup_ui(self):
        """Setup UI components."""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("📊 История анализов")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #0d7377; padding: 10px;")
        layout.addWidget(title)
        
        # Controls
        controls_layout = QHBoxLayout()
        
        # Filter
        filter_label = QLabel("Фильтр:")
        filter_label.setStyleSheet("color: #cccccc;")
        controls_layout.addWidget(filter_label)
        
        self.filter_combo = QComboBox()
        self.filter_combo.addItems([
            "Все",
            "Анализ текста",
            "Анализ изображений",
            "Парсинг"
        ])
        self.filter_combo.setStyleSheet("""
            QComboBox {
                background-color: #2d2d2d;
                border: 1px solid #555555;
                border-radius: 5px;
                padding: 5px 10px;
                color: #cccccc;
                min-width: 150px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox::down-arrow {
                image: none;
                border: none;
            }
        """)
        self.filter_combo.currentTextChanged.connect(self.on_filter_changed)
        controls_layout.addWidget(self.filter_combo)
        
        controls_layout.addStretch()
        
        # Refresh button
        self.refresh_button = QPushButton("🔄 Обновить")
        self.refresh_button.setStyleSheet("""
            QPushButton {
                background-color: #0d7377;
                color: white;
                border: none;
                padding: 8px 20px;
                font-size: 13px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #14ffec;
                color: #1e1e1e;
            }
        """)
        self.refresh_button.clicked.connect(self.load_history)
        controls_layout.addWidget(self.refresh_button)
        
        # Clear all button
        self.clear_button = QPushButton("🗑️ Очистить всё")
        self.clear_button.setStyleSheet("""
            QPushButton {
                background-color: #e71d36;
                color: white;
                border: none;
                padding: 8px 20px;
                font-size: 13px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #ff4757;
            }
        """)
        self.clear_button.clicked.connect(self.clear_all_history)
        controls_layout.addWidget(self.clear_button)
        
        layout.addLayout(controls_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Тип", "Дата/Время", "Превью", "Действия"])
        
        # Style table
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #2d2d2d;
                border: 1px solid #555555;
                border-radius: 5px;
                color: #cccccc;
                gridline-color: #555555;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QTableWidget::item:selected {
                background-color: #0d7377;
            }
            QHeaderView::section {
                background-color: #1e1e1e;
                color: #cccccc;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        """)
        
        # Configure columns
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        
        layout.addWidget(self.table)
        
        self.setLayout(layout)
    
    def on_filter_changed(self, filter_text: str):
        """Handle filter change.
        
        Args:
            filter_text: Selected filter text
        """
        self.load_history()
    
    def load_history(self):
        """Load history from backend."""
        # Get filter
        filter_text = self.filter_combo.currentText()
        entry_type = None
        
        if filter_text == "Анализ текста":
            entry_type = "text_analysis"
        elif filter_text == "Анализ изображений":
            entry_type = "image_analysis"
        elif filter_text == "Парсинг":
            entry_type = "parser"
        
        # Disable refresh button
        self.refresh_button.setEnabled(False)
        self.refresh_button.setText("⏳ Загрузка...")
        
        # Start loading in background
        self.worker = HistoryWorker(self.api_client, entry_type=entry_type)
        self.worker.finished.connect(self.on_history_loaded)
        self.worker.error.connect(self.on_history_error)
        self.worker.start()
    
    def on_history_loaded(self, result: dict):
        """Handle history loaded.
        
        Args:
            result: History result dictionary
        """
        self.refresh_button.setEnabled(True)
        self.refresh_button.setText("🔄 Обновить")
        
        self.current_entries = result.get('entries', [])
        self.populate_table()
    
    def populate_table(self):
        """Populate table with history entries."""
        self.table.setRowCount(0)
        
        for entry in self.current_entries:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # Type
            entry_type = entry.get('type', '')
            type_icon = {
                'text_analysis': '📝 Текст',
                'image_analysis': '🖼️ Изображение',
                'parser': '🕷️ Парсинг'
            }.get(entry_type, entry_type)
            
            self.table.setItem(row, 0, QTableWidgetItem(type_icon))
            
            # Timestamp
            timestamp = entry.get('timestamp', '')
            if 'T' in timestamp:
                timestamp = timestamp.replace('T', ' ').split('.')[0]
            self.table.setItem(row, 1, QTableWidgetItem(timestamp))
            
            # Preview
            preview = self._get_preview(entry)
            preview_item = QTableWidgetItem(preview)
            preview_item.setToolTip(preview)
            self.table.setItem(row, 2, preview_item)
            
            # Delete button
            delete_button = QPushButton("🗑️")
            delete_button.setStyleSheet("""
                QPushButton {
                    background-color: #e71d36;
                    color: white;
                    border: none;
                    padding: 5px 10px;
                    border-radius: 3px;
                }
                QPushButton:hover {
                    background-color: #ff4757;
                }
            """)
            delete_button.clicked.connect(lambda checked, e=entry: self.delete_entry(e))
            self.table.setCellWidget(row, 3, delete_button)
    
    def _get_preview(self, entry: dict) -> str:
        """Get preview text for entry.
        
        Args:
            entry: History entry
            
        Returns:
            Preview text
        """
        data = entry.get('data', {})
        entry_type = entry.get('type', '')
        
        if entry_type == 'text_analysis':
            content = data.get('content', '')
            return content[:100] + '...' if len(content) > 100 else content
        elif entry_type == 'image_analysis':
            avg_score = sum([
                data.get('design_score', 0),
                data.get('visual_style_score', 0),
                data.get('typography_score', 0),
                data.get('color_palette_score', 0),
                data.get('composition_score', 0),
                data.get('animation_potential', 0),
                data.get('brand_consistency', 0),
                data.get('emotional_impact', 0)
            ]) / 8
            return f"Средняя оценка: {avg_score:.1f}/10"
        elif entry_type == 'parser':
            url = data.get('url', '')
            title = data.get('title', '')
            return f"{title} ({url})" if title else url
        
        return "N/A"
    
    def delete_entry(self, entry: dict):
        """Delete history entry.
        
        Args:
            entry: Entry to delete
        """
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Удалить эту запись из истории?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                entry_id = entry.get('id')
                self.api_client.delete_history_entry(entry_id)
                self.load_history()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось удалить запись:\n{str(e)}")
    
    def clear_all_history(self):
        """Clear all history."""
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Удалить ВСЮ историю анализов?\nЭто действие нельзя отменить!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Delete all entries one by one
                for entry in self.current_entries:
                    self.api_client.delete_history_entry(entry.get('id'))
                
                self.load_history()
                QMessageBox.information(self, "Успех", "История очищена")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось очистить историю:\n{str(e)}")
    
    def on_history_error(self, error: str):
        """Handle history loading error.
        
        Args:
            error: Error message
        """
        self.refresh_button.setEnabled(True)
        self.refresh_button.setText("🔄 Обновить")
        
        QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить историю:\n{error}")

