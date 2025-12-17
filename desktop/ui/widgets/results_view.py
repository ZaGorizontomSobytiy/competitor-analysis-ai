"""Results display widget with charts."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QScrollArea, QFrame, QProgressBar
)
from PyQt6.QtCore import Qt
from typing import Dict, List


class ResultsView(QWidget):
    """Widget for displaying analysis results with visualizations."""
    
    def __init__(self):
        """Initialize results view."""
        super().__init__()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI components."""
        layout = QVBoxLayout()
        
        # Scroll area for results
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #1e1e1e;
            }
        """)
        
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout()
        self.content_widget.setLayout(self.content_layout)
        
        scroll.setWidget(self.content_widget)
        layout.addWidget(scroll)
        
        self.setLayout(layout)
    
    def clear(self):
        """Clear all results."""
        while self.content_layout.count():
            child = self.content_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
    
    def show_text_analysis(self, data: Dict):
        """Display text analysis results.
        
        Args:
            data: Analysis result dictionary
        """
        self.clear()
        
        result = data.get('result', {})
        analysis = result.get('analysis', {})
        
        # Title
        title = QLabel("📝 Результаты анализа текста")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #0d7377; padding: 10px;")
        self.content_layout.addWidget(title)
        
        # Display each section
        sections = [
            ('Основные темы', analysis.get('main_topics', [])),
            ('Целевая аудитория', analysis.get('target_audience', '')),
            ('Тон и стиль', analysis.get('tone', '')),
            ('Сильные стороны', analysis.get('strengths', [])),
            ('Слабые стороны', analysis.get('weaknesses', [])),
            ('Рекомендации', analysis.get('recommendations', []))
        ]
        
        for section_title, section_data in sections:
            self._add_section(section_title, section_data)
        
        self.content_layout.addStretch()
    
    def show_image_analysis(self, data: Dict):
        """Display image analysis results with scores.
        
        Args:
            data: Analysis result dictionary
        """
        self.clear()
        
        result = data.get('result', {})
        
        # Title
        title = QLabel("🖼️ Результаты анализа изображения")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #0d7377; padding: 10px;")
        self.content_layout.addWidget(title)
        
        # Average score
        avg_score = data.get('average_score', 0)
        avg_label = QLabel(f"Средняя оценка: {avg_score:.1f}/10")
        avg_label.setStyleSheet("font-size: 16px; color: #14ffec; padding: 5px;")
        self.content_layout.addWidget(avg_label)
        
        # Scores
        scores_frame = QFrame()
        scores_frame.setStyleSheet("""
            QFrame {
                background-color: #2d2d2d;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        scores_layout = QVBoxLayout()
        
        score_fields = [
            ('Качество дизайна', 'design_score'),
            ('Визуальный стиль', 'visual_style_score'),
            ('Типографика', 'typography_score'),
            ('Цветовая палитра', 'color_palette_score'),
            ('Композиция', 'composition_score'),
            ('Потенциал анимации', 'animation_potential'),
            ('Соответствие бренду', 'brand_consistency'),
            ('Эмоциональное воздействие', 'emotional_impact')
        ]
        
        for label, field in score_fields:
            score = result.get(field, 0)
            scores_layout.addWidget(self._create_score_bar(label, score))
        
        scores_frame.setLayout(scores_layout)
        self.content_layout.addWidget(scores_frame)
        
        # Recommendations
        anim_recs = result.get('animation_recommendations', [])
        if anim_recs:
            self._add_section('🎬 Рекомендации по анимации', anim_recs)
        
        creative_impr = result.get('creative_improvements', [])
        if creative_impr:
            self._add_section('💡 Креативные улучшения', creative_impr)
        
        # Overall analysis
        overall = result.get('overall_analysis')
        if overall:
            self._add_section('📊 Общий вывод', overall)
        
        self.content_layout.addStretch()
    
    def _create_score_bar(self, label: str, score: int) -> QWidget:
        """Create score progress bar.
        
        Args:
            label: Score label
            score: Score value (0-10)
            
        Returns:
            Widget with score bar
        """
        widget = QWidget()
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 5, 0, 5)
        
        # Label
        label_widget = QLabel(label)
        label_widget.setStyleSheet("color: #cccccc; min-width: 200px;")
        label_widget.setFixedWidth(200)
        
        # Progress bar
        progress = QProgressBar()
        progress.setMinimum(0)
        progress.setMaximum(10)
        progress.setValue(score)
        progress.setFormat(f"{score}/10")
        
        # Color based on score
        if score >= 8:
            color = "#14ffec"
        elif score >= 6:
            color = "#0d7377"
        elif score >= 4:
            color = "#ff9f1c"
        else:
            color = "#e71d36"
        
        progress.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid #555;
                border-radius: 5px;
                text-align: center;
                color: white;
                background-color: #1e1e1e;
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 4px;
            }}
        """)
        
        layout.addWidget(label_widget)
        layout.addWidget(progress)
        
        widget.setLayout(layout)
        return widget
    
    def _add_section(self, title: str, content):
        """Add a section to results.
        
        Args:
            title: Section title
            content: Section content (string or list)
        """
        # Section frame
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #2d2d2d;
                border-radius: 10px;
                padding: 15px;
                margin: 5px;
            }
        """)
        layout = QVBoxLayout()
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #0d7377;")
        layout.addWidget(title_label)
        
        # Content
        if isinstance(content, list):
            for item in content:
                item_label = QLabel(f"• {item}")
                item_label.setWordWrap(True)
                item_label.setStyleSheet("color: #cccccc; padding-left: 10px;")
                layout.addWidget(item_label)
        else:
            content_label = QLabel(str(content))
            content_label.setWordWrap(True)
            content_label.setStyleSheet("color: #cccccc;")
            layout.addWidget(content_label)
        
        frame.setLayout(layout)
        self.content_layout.addWidget(frame)

