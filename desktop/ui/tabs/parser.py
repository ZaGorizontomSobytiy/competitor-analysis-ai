"""Parser tab for web scraping."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QLabel, QTextEdit, QMessageBox
)
from PyQt6.QtCore import QThread, pyqtSignal
import json

from desktop.services import APIClient


class ParserWorker(QThread):
    """Worker thread for parsing."""
    
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    
    def __init__(self, api_client: APIClient, url: str = None, auto: bool = False, analyze: bool = False):
        super().__init__()
        self.api_client = api_client
        self.url = url
        self.auto = auto
        self.analyze = analyze
    
    def run(self):
        """Run parsing in background."""
        try:
            if self.auto:
                result = self.api_client.parse_auto()
            else:
                result = self.api_client.parse_url(self.url, analyze=self.analyze)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class AIAnalysisWorker(QThread):
    """Worker thread for AI analysis of already parsed data."""
    
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)
    
    def __init__(self, api_client: APIClient, parse_result: dict):
        super().__init__()
        self.api_client = api_client
        self.parse_result = parse_result
    
    def run(self):
        """Run AI analysis on stored parsed data."""
        try:
            result_data = self.parse_result.get('result', {})
            
            self.progress.emit("📦 Используем УЖЕ СПАРСЕННЫЕ данные (БЕЗ повторного парсинга)")
            self.progress.emit(f"   URL: {result_data.get('url')}")
            self.progress.emit(f"   Title: {result_data.get('title')}")
            self.progress.emit(f"   Screenshot: {result_data.get('screenshot_path')}")
            self.progress.emit("")
            
            # Prepare text for analysis
            content = result_data.get('main_content', '') or result_data.get('description', '') or ''
            
            if not content and not result_data.get('title'):
                raise Exception("Нет текстового контента для анализа")
            
            # Combine available text
            text_to_analyze = f"""
URL: {result_data.get('url')}
Заголовок: {result_data.get('title', 'Нет')}
Описание: {result_data.get('description', 'Нет')}
Контент: {content[:1000]}
Ключевые слова: {', '.join(result_data.get('keywords', []))}
Технологии: {', '.join(result_data.get('tech_stack', []))}
"""
            
            self.progress.emit("🤖 Отправка текста на AI-анализ...")
            
            # Analyze text
            text_result = self.api_client.analyze_text(text_to_analyze)
            
            self.progress.emit("✅ Текстовый анализ завершен!")
            
            ai_analysis = {
                'content_analysis': text_result.get('result', {})
            }
            
            # Analyze screenshot if exists
            screenshot_path = result_data.get('screenshot_path')
            if screenshot_path:
                try:
                    import os
                    if os.path.exists(screenshot_path):
                        self.progress.emit("🎨 Отправка скриншота на визуальный анализ...")
                        image_result = self.api_client.analyze_image(screenshot_path)
                        ai_analysis['visual_analysis'] = image_result.get('result', {})
                        self.progress.emit("✅ Визуальный анализ завершен!")
                except Exception as e:
                    self.progress.emit(f"⚠️ Визуальный анализ пропущен: {str(e)}")
                    ai_analysis['visual_analysis'] = {'error': str(e)}
            
            # Return combined result
            result_data['ai_analysis'] = ai_analysis
            self.finished.emit({'success': True, 'result': result_data})
            
        except Exception as e:
            import traceback
            error_details = f"{str(e)}\n\nTraceback:\n{traceback.format_exc()}"
            self.error.emit(error_details)


class ParserTab(QWidget):
    """Tab for web parsing functionality."""
    
    def __init__(self, api_client: APIClient):
        """Initialize parser tab.
        
        Args:
            api_client: API client instance
        """
        super().__init__()
        self.api_client = api_client
        self.worker = None
        self.last_parse_result = None  # Store last parsed data
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI components."""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("🕷️ Парсинг конкурентов")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #0d7377; padding: 10px;")
        layout.addWidget(title)
        
        # Description
        desc = QLabel("Автоматический сбор данных с сайтов конкурентов")
        desc.setStyleSheet("font-size: 13px; color: #888888;")
        layout.addWidget(desc)
        
        # URL input section
        url_label = QLabel("Парсинг одного URL:")
        url_label.setStyleSheet("font-size: 14px; color: #cccccc; margin-top: 10px;")
        layout.addWidget(url_label)
        
        url_layout = QHBoxLayout()
        
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://example.com")
        self.url_input.setStyleSheet("""
            QLineEdit {
                background-color: #2d2d2d;
                border: 1px solid #555555;
                border-radius: 5px;
                padding: 10px;
                color: #cccccc;
                font-size: 13px;
            }
        """)
        
        self.parse_button = QPushButton("🔍 Парсить")
        self.parse_button.setStyleSheet("""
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
        self.parse_button.clicked.connect(self.parse_url)
        
        url_layout.addWidget(self.url_input)
        url_layout.addWidget(self.parse_button)
        layout.addLayout(url_layout)
        
        # Auto parse section
        auto_label = QLabel("Автоматический парсинг всех конкурентов:")
        auto_label.setStyleSheet("font-size: 14px; color: #cccccc; margin-top: 10px;")
        layout.addWidget(auto_label)
        
        self.auto_parse_button = QPushButton("🚀 Автопарсинг (dzen.ru, vc.ru, habr.com)")
        self.auto_parse_button.setStyleSheet("""
            QPushButton {
                background-color: #ff9f1c;
                color: #1e1e1e;
                border: none;
                padding: 12px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #ffbf69;
            }
            QPushButton:disabled {
                background-color: #555555;
                color: #888888;
            }
        """)
        self.auto_parse_button.clicked.connect(self.auto_parse)
        layout.addWidget(self.auto_parse_button)
        
        # VPN AI Analysis button (hidden by default)
        self.vpn_analyze_button = QPushButton("🔐 Включите VPN и нажмите для AI-анализа")
        self.vpn_analyze_button.setStyleSheet("""
            QPushButton {
                background-color: #2d7dd2;
                color: white;
                border: none;
                padding: 15px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 5px;
                margin-top: 10px;
            }
            QPushButton:hover {
                background-color: #4a9eff;
            }
            QPushButton:disabled {
                background-color: #555555;
                color: #888888;
            }
        """)
        self.vpn_analyze_button.clicked.connect(self.analyze_with_ai)
        self.vpn_analyze_button.hide()  # Hidden by default
        layout.addWidget(self.vpn_analyze_button)
        
        # Results area
        results_label = QLabel("Результаты парсинга:")
        results_label.setStyleSheet("font-size: 14px; color: #cccccc; margin-top: 10px;")
        layout.addWidget(results_label)
        
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        self.results_text.setStyleSheet("""
            QTextEdit {
                background-color: #2d2d2d;
                border: 1px solid #555555;
                border-radius: 5px;
                padding: 10px;
                color: #cccccc;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 12px;
            }
        """)
        layout.addWidget(self.results_text)
        
        self.setLayout(layout)
    
    def parse_url(self):
        """Parse single URL."""
        url = self.url_input.text().strip()
        
        if not url:
            QMessageBox.warning(self, "Ошибка", "Введите URL для парсинга")
            return
        
        if not url.startswith(('http://', 'https://')):
            QMessageBox.warning(self, "Ошибка", "URL должен начинаться с http:// или https://")
            return
        
        # Disable buttons during parsing
        self.parse_button.setEnabled(False)
        self.auto_parse_button.setEnabled(False)
        self.parse_button.setText("⏳ Парсинг...")
        
        # Clear previous results
        self.results_text.clear()
        self.results_text.append(f"Парсинг {url}...\n")
        
        # Start parsing in background
        self.worker = ParserWorker(self.api_client, url=url)
        self.worker.finished.connect(self.on_parsing_finished)
        self.worker.error.connect(self.on_parsing_error)
        self.worker.start()
    
    def auto_parse(self):
        """Auto parse all competitors."""
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Запустить автоматический парсинг всех конкурентов?\nЭто может занять несколько минут.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        # Disable buttons during parsing
        self.parse_button.setEnabled(False)
        self.auto_parse_button.setEnabled(False)
        self.auto_parse_button.setText("⏳ Парсинг...")
        
        # Clear previous results
        self.results_text.clear()
        self.results_text.append("Автоматический парсинг конкурентов...\n")
        
        # Start parsing in background
        self.worker = ParserWorker(self.api_client, auto=True)
        self.worker.finished.connect(self.on_parsing_finished)
        self.worker.error.connect(self.on_parsing_error)
        self.worker.start()
    
    def on_parsing_finished(self, result: dict):
        """Handle parsing completion.
        
        Args:
            result: Parsing result dictionary
        """
        self.parse_button.setEnabled(True)
        self.auto_parse_button.setEnabled(True)
        self.parse_button.setText("🔍 Парсить")
        self.auto_parse_button.setText("🚀 Автопарсинг (dzen.ru, vc.ru, habr.com)")
        
        # Store result for AI analysis
        self.last_parse_result = result
        
        # Display results
        if result.get('success'):
            # Check if single or multiple results
            if 'results' in result:
                # Multiple results (auto parse)
                self.results_text.append(f"✅ Успешно обработано {result.get('total', 0)} сайтов\n")
                
                for item in result['results']:
                    self._display_parser_result(item)
            else:
                # Single result
                self._display_parser_result(result.get('result', {}))
            
            # Show VPN button for AI analysis
            self.vpn_analyze_button.show()
            self.results_text.append("\n" + "=" * 60)
            self.results_text.append("💡 Парсинг завершен! Включите VPN и нажмите кнопку для AI-анализа")
            self.results_text.append("=" * 60 + "\n")
        else:
            self.vpn_analyze_button.hide()
            self.results_text.append("❌ Парсинг не удался\n")
    
    def _display_parser_result(self, result: dict):
        """Display single parser result.
        
        Args:
            result: Parser result dictionary
        """
        self.results_text.append("\n" + "=" * 60)
        self.results_text.append(f"URL: {result.get('url', 'N/A')}")
        self.results_text.append(f"Время: {result.get('timestamp', 'N/A')}")
        
        if result.get('success'):
            self.results_text.append(f"\n📌 Title: {result.get('title', 'N/A')}")
            self.results_text.append(f"📝 Description: {result.get('description', 'N/A')}")
            
            keywords = result.get('keywords', [])
            if keywords:
                self.results_text.append(f"🔑 Keywords: {', '.join(keywords)}")
            
            tech_stack = result.get('tech_stack', [])
            if tech_stack:
                self.results_text.append(f"⚙️ Tech Stack: {', '.join(tech_stack)}")
            
            screenshot = result.get('screenshot_path')
            if screenshot:
                self.results_text.append(f"📸 Screenshot: {screenshot}")
            
            headings = result.get('headings', [])
            if headings:
                self.results_text.append(f"\n📊 Заголовки ({len(headings)}):")
                for heading in headings[:5]:  # Show first 5
                    self.results_text.append(f"  • {heading}")
        else:
            self.results_text.append(f"❌ Ошибка: {result.get('error', 'Unknown error')}")
        
        self.results_text.append("=" * 60)
    
    def analyze_with_ai(self):
        """Analyze parsed data with AI (requires VPN)."""
        if not self.last_parse_result:
            QMessageBox.warning(self, "Ошибка", "Нет данных для анализа. Сначала выполните парсинг.")
            return
        
        # Get URL from last parse result
        result_data = self.last_parse_result.get('result', {})
        url = result_data.get('url')
        
        if not url:
            QMessageBox.warning(self, "Ошибка", "URL не найден в результатах парсинга.")
            return
        
        reply = QMessageBox.question(
            self,
            "AI-Анализ",
            "Убедитесь, что VPN ВКЛЮЧЕН!\n\n"
            "AI-анализ требует подключения к OpenRouter API.\n"
            "Будут проанализированы сохраненные данные парсинга.\n\n"
            "Продолжить?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        self.vpn_analyze_button.setEnabled(False)
        self.vpn_analyze_button.setText("⏳ Анализирую с AI...")
        self.parse_button.setEnabled(False)
        self.auto_parse_button.setEnabled(False)
        
        self.results_text.append("\n" + "=" * 60)
        self.results_text.append("🤖 ЗАПУСК AI-АНАЛИЗА")
        self.results_text.append("=" * 60)
        self.results_text.append(f"📍 URL: {url}")
        self.results_text.append("🔍 Анализируем СОХРАНЕННЫЕ данные (БЕЗ повторного парсинга)...")
        self.results_text.append("")
        
        # Start AI analysis in background with stored data
        self.ai_worker = AIAnalysisWorker(self.api_client, self.last_parse_result)
        self.ai_worker.finished.connect(self.on_ai_analysis_finished)
        self.ai_worker.error.connect(self.on_ai_analysis_error)
        self.ai_worker.progress.connect(lambda msg: self.results_text.append(msg))
        self.ai_worker.start()
    
    def on_ai_analysis_finished(self, result: dict):
        """Handle AI analysis completion."""
        self.vpn_analyze_button.setEnabled(True)
        self.vpn_analyze_button.setText("🔐 Включите VPN и нажмите для AI-анализа")
        self.parse_button.setEnabled(True)
        self.auto_parse_button.setEnabled(True)
        
        self.results_text.append("\n🔍 ОТЛАДКА РЕЗУЛЬТАТА:")
        self.results_text.append(f"   Success: {result.get('success')}")
        self.results_text.append(f"   Keys: {list(result.keys())}")
        
        if result.get('success'):
            result_data = result.get('result', {})
            self.results_text.append(f"   Result keys: {list(result_data.keys())}")
            ai_analysis = result_data.get('ai_analysis', {})
            
            if ai_analysis and 'error' not in ai_analysis:
                self.results_text.append("\n✅ AI-АНАЛИЗ ЗАВЕРШЕН!")
                self.results_text.append("=" * 60)
                
                # Content Analysis
                content_analysis = ai_analysis.get('content_analysis', {})
                if content_analysis and 'error' not in content_analysis:
                    self.results_text.append("\n📝 АНАЛИЗ КОНТЕНТА:")
                    self.results_text.append("")
                    
                    if 'main_topics' in content_analysis:
                        self.results_text.append(f"🎯 Основные темы: {', '.join(content_analysis['main_topics'])}")
                    
                    if 'target_audience' in content_analysis:
                        self.results_text.append(f"👥 Целевая аудитория: {content_analysis['target_audience']}")
                    
                    if 'tone' in content_analysis:
                        self.results_text.append(f"🎨 Тон: {content_analysis['tone']}")
                    
                    if 'strengths' in content_analysis:
                        self.results_text.append("\n✅ Сильные стороны:")
                        for strength in content_analysis['strengths']:
                            self.results_text.append(f"  • {strength}")
                    
                    if 'weaknesses' in content_analysis:
                        self.results_text.append("\n⚠️ Слабые стороны:")
                        for weakness in content_analysis['weaknesses']:
                            self.results_text.append(f"  • {weakness}")
                    
                    if 'recommendations' in content_analysis:
                        self.results_text.append("\n💡 Рекомендации:")
                        for rec in content_analysis['recommendations']:
                            self.results_text.append(f"  • {rec}")
                
                # Visual Analysis
                visual_analysis = ai_analysis.get('visual_analysis', {})
                if visual_analysis and 'error' not in visual_analysis:
                    self.results_text.append("\n" + "=" * 60)
                    self.results_text.append("🎨 ВИЗУАЛЬНЫЙ АНАЛИЗ:")
                    self.results_text.append("")
                    
                    scores = {
                        'design_score': 'Дизайн',
                        'visual_style_score': 'Визуальный стиль',
                        'typography_score': 'Типографика',
                        'color_palette_score': 'Цветовая палитра',
                        'composition_score': 'Композиция',
                        'animation_potential': 'Потенциал анимации',
                        'brand_consistency': 'Соответствие бренду',
                        'emotional_impact': 'Эмоциональное воздействие'
                    }
                    
                    for key, label in scores.items():
                        if key in visual_analysis:
                            score = visual_analysis[key]
                            self.results_text.append(f"  {label}: {score}/10")
                    
                    if 'overall_analysis' in visual_analysis:
                        self.results_text.append(f"\n📊 Общий вывод: {visual_analysis['overall_analysis']}")
                    
                    if 'creative_improvements' in visual_analysis:
                        self.results_text.append("\n💡 Креативные улучшения:")
                        for imp in visual_analysis['creative_improvements']:
                            self.results_text.append(f"  • {imp}")
                
                self.results_text.append("\n" + "=" * 60)
                self.results_text.append("✨ AI-АНАЛИЗ ГОТОВ!")
                self.results_text.append("=" * 60 + "\n")
            else:
                error_msg = ai_analysis.get('error', 'Неизвестная ошибка')
                self.results_text.append(f"\n❌ Ошибка AI-анализа: {error_msg}")
                self.results_text.append(f"📋 AI-анализ данные: {json.dumps(ai_analysis, ensure_ascii=False, indent=2)}\n")
        else:
            error = result.get('error', 'Неизвестная ошибка')
            self.results_text.append(f"\n❌ AI-анализ не удался!")
            self.results_text.append(f"📋 Ошибка: {error}")
            self.results_text.append(f"📋 Полный ответ: {json.dumps(result, ensure_ascii=False, indent=2)}\n")
    
    def on_ai_analysis_error(self, error: str):
        """Handle AI analysis error."""
        self.vpn_analyze_button.setEnabled(True)
        self.vpn_analyze_button.setText("🔐 Включите VPN и нажмите для AI-анализа")
        self.parse_button.setEnabled(True)
        self.auto_parse_button.setEnabled(True)
        
        self.results_text.append("\n" + "=" * 60)
        self.results_text.append("❌ ОШИБКА AI-АНАЛИЗА")
        self.results_text.append("=" * 60)
        self.results_text.append("")
        self.results_text.append("📋 ДЕТАЛИ ОШИБКИ:")
        self.results_text.append(error)
        self.results_text.append("")
        self.results_text.append("💡 ВОЗМОЖНЫЕ ПРИЧИНЫ:")
        self.results_text.append("   1. VPN не включен - OpenRouter API недоступен")
        self.results_text.append("   2. Backend не может подключиться к OpenRouter")
        self.results_text.append("   3. Закончились кредиты на OpenRouter")
        self.results_text.append("   4. Сайт заблокировал парсинг")
        self.results_text.append("")
        self.results_text.append("🔧 ЧТО ПОПРОБОВАТЬ:")
        self.results_text.append("   • Убедитесь, что VPN ВКЛЮЧЕН")
        self.results_text.append("   • Проверьте баланс на openrouter.ai")
        self.results_text.append("   • Попробуйте простой сайт: example.com")
        self.results_text.append("=" * 60 + "\n")
        
        # Show short version in dialog
        short_error = error.split('\n')[0] if '\n' in error else error
        QMessageBox.critical(
            self,
            "Ошибка AI-анализа",
            f"Не удалось выполнить AI-анализ:\n\n{short_error}\n\n"
            "Подробности в окне результатов.\n"
            "Убедитесь, что VPN включен!"
        )
    
    def on_parsing_error(self, error: str):
        """Handle parsing error.
        
        Args:
            error: Error message
        """
        self.parse_button.setEnabled(True)
        self.auto_parse_button.setEnabled(True)
        self.parse_button.setText("🔍 Парсить")
        self.auto_parse_button.setText("🚀 Автопарсинг (dzen.ru, vc.ru, habr.com)")
        self.vpn_analyze_button.hide()
        
        self.results_text.append(f"\n❌ Ошибка: {error}\n")
        QMessageBox.critical(self, "Ошибка парсинга", f"Не удалось выполнить парсинг:\n{error}")

