"""Drag and Drop upload zone widget."""

from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QDragEnterEvent, QDropEvent


class UploadZone(QFrame):
    """Drag and drop zone for file uploads."""
    
    file_dropped = pyqtSignal(str)  # Emits file path
    
    def __init__(self, file_types: str = "Images (*.png *.jpg *.jpeg *.gif *.webp)"):
        """Initialize upload zone.
        
        Args:
            file_types: Accepted file types description
        """
        super().__init__()
        self.file_types = file_types
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI components."""
        self.setAcceptDrops(True)
        self.setFrameStyle(QFrame.Shape.StyledPanel | QFrame.Shadow.Raised)
        self.setStyleSheet("""
            UploadZone {
                background-color: #2d2d2d;
                border: 2px dashed #555555;
                border-radius: 10px;
                min-height: 150px;
            }
            UploadZone:hover {
                border-color: #0d7377;
                background-color: #333333;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Icon label
        icon_label = QLabel("📁")
        icon_label.setStyleSheet("font-size: 48px; border: none;")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Text label
        text_label = QLabel("Перетащите файл сюда\nили нажмите для выбора")
        text_label.setStyleSheet("""
            font-size: 14px;
            color: #888888;
            border: none;
        """)
        text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Type label
        type_label = QLabel(self.file_types)
        type_label.setStyleSheet("""
            font-size: 11px;
            color: #666666;
            border: none;
        """)
        type_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(icon_label)
        layout.addWidget(text_label)
        layout.addWidget(type_label)
        
        self.setLayout(layout)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """Handle drag enter event."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet("""
                UploadZone {
                    background-color: #3d3d3d;
                    border: 2px solid #0d7377;
                    border-radius: 10px;
                    min-height: 150px;
                }
            """)
    
    def dragLeaveEvent(self, event):
        """Handle drag leave event."""
        self.setStyleSheet("""
            UploadZone {
                background-color: #2d2d2d;
                border: 2px dashed #555555;
                border-radius: 10px;
                min-height: 150px;
            }
            UploadZone:hover {
                border-color: #0d7377;
                background-color: #333333;
            }
        """)
    
    def dropEvent(self, event: QDropEvent):
        """Handle drop event."""
        files = [url.toLocalFile() for url in event.mimeData().urls()]
        if files:
            self.file_dropped.emit(files[0])
        
        # Reset style
        self.dragLeaveEvent(event)
    
    def mousePressEvent(self, event):
        """Handle mouse click to open file dialog."""
        from PyQt6.QtWidgets import QFileDialog
        
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите файл",
            "",
            self.file_types
        )
        
        if file_path:
            self.file_dropped.emit(file_path)

