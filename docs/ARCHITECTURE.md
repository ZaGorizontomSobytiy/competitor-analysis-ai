# Architecture Documentation

Comprehensive architecture overview of Competitor Monitor Desktop Edition.

## System Overview

Competitor Monitor is a client-server application consisting of:
1. **Backend API** - Flask REST API with AI integration
2. **Desktop Client** - PyQt6 GUI application
3. **AI Services** - OpenRouter API integration
4. **Web Parser** - Selenium-based scraping

```
┌─────────────────────────────────────────────────────────┐
│                  Desktop Application                     │
│                       (PyQt6)                           │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP/REST
                       ▼
┌─────────────────────────────────────────────────────────┐
│                    Backend API                           │
│                      (Flask)                            │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   OpenRouter│  │   Selenium   │  │   History    │  │
│  │   Service   │  │   Parser     │  │   Service    │  │
│  └─────────────┘  └──────────────┘  └──────────────┘  │
└──────────┬──────────────────┬────────────────┬─────────┘
           │                  │                │
           ▼                  ▼                ▼
    ┌──────────┐      ┌──────────┐    ┌──────────┐
    │OpenRouter│      │Competitor│    │ History  │
    │   API    │      │ Websites │    │   JSON   │
    └──────────┘      └──────────┘    └──────────┘
```

## SOLID Principles Implementation

### 1. Single Responsibility Principle (SRP)

Each module has one well-defined responsibility:

**Backend Services:**
- `openrouter_service.py` - AI API communication only
- `parser_service.py` - Web scraping only
- `history_service.py` - History management only

**Desktop UI:**
- `text_analysis.py` - Text analysis UI only
- `image_analysis.py` - Image analysis UI only
- `parser.py` - Parser UI only
- `history.py` - History UI only

### 2. Open/Closed Principle (OCP)

System is open for extension, closed for modification:

**AI Models:**
```python
# Easy to add new models without changing code
Config.TEXT_MODEL = "new/model-name"
Config.VISION_MODEL = "new/vision-model"
```

**Competitor URLs:**
```python
# Add competitors without code changes
COMPETITOR_URLS.append("https://new-competitor.com")
```

### 3. Liskov Substitution Principle (LSP)

Subclasses can replace parent classes:

```python
class BaseAnalyzer:
    def analyze(self, data): pass

class TextAnalyzer(BaseAnalyzer):
    def analyze(self, data):
        # Compatible with BaseAnalyzer interface
        return result

class ImageAnalyzer(BaseAnalyzer):
    def analyze(self, data):
        # Compatible with BaseAnalyzer interface
        return result
```

### 4. Interface Segregation Principle (ISP)

Clients depend only on interfaces they use:

```python
# Separate interfaces for different analysis types
class ITextAnalyzer:
    def analyze_text(self, content: str) -> dict: pass

class IImageAnalyzer:
    def analyze_image(self, image_path: str) -> dict: pass

class IParser:
    def parse_url(self, url: str) -> ParserResult: pass
```

### 5. Dependency Inversion Principle (DIP)

High-level modules depend on abstractions:

```python
# Desktop app depends on API interface, not implementation
class APIClient:
    def analyze_text(self, content: str) -> dict:
        # Abstract HTTP communication
        pass

# Can easily swap backend implementation
```

## Component Architecture

### Backend API Layer

```
backend/
├── app.py                     # Flask application & routing
├── config.py                  # Configuration management
│
├── services/                  # Business logic (SOLID)
│   ├── openrouter_service.py # AI integration
│   │   ├── OpenRouterClient  # API client
│   │   └── PromptBuilder     # Prompt engineering
│   │
│   ├── parser_service.py     # Web scraping
│   │   ├── SeleniumParser    # Single URL parsing
│   │   └── AutoParser        # Bulk parsing
│   │
│   └── history_service.py    # Data persistence
│       └── HistoryService    # CRUD operations
│
├── models/                    # Data models
│   ├── analysis_result.py
│   │   ├── TextAnalysisResult
│   │   ├── ImageAnalysisResult
│   │   └── AnalysisResultEncoder
│   │
│   └── parser_result.py
│       ├── ParserResult
│       └── ParserResultEncoder
│
└── utils/                     # Utilities
    └── validators.py          # Input validation
```

### Desktop Application Layer

```
desktop/
├── main.py                    # Entry point
│
├── ui/                        # User interface
│   ├── main_window.py        # Main window
│   │
│   ├── tabs/                 # Tab widgets
│   │   ├── text_analysis.py  # Text analysis UI
│   │   ├── image_analysis.py # Image analysis UI
│   │   ├── parser.py         # Parser UI
│   │   └── history.py        # History UI
│   │
│   └── widgets/              # Reusable components
│       ├── results_view.py   # Results display
│       ├── upload_zone.py    # Drag & Drop
│       └── charts.py         # Visualizations
│
├── services/                 # Backend communication
│   └── api_client.py        # HTTP client
│
└── assets/                   # Resources
    ├── icons/               # Application icons
    └── styles/              # QSS stylesheets
```

## Data Flow

### Text Analysis Flow

```
User Input (Desktop)
    ↓
API Client (Desktop)
    ↓ HTTP POST /api/analyze/text
Backend API (Flask)
    ↓
OpenRouter Service
    ↓ OpenRouter API
AI Model (Claude/GPT)
    ↓ JSON Response
OpenRouter Service
    ↓
History Service (Save)
    ↓
API Response
    ↓
Desktop UI (Display)
```

### Image Analysis Flow

```
User Upload Image (Desktop)
    ↓
API Client (Desktop)
    ↓ HTTP POST /api/analyze/image (multipart)
Backend API (Flask)
    ↓ Save to temp file
OpenRouter Service
    ↓ Base64 encode image
    ↓ OpenRouter Vision API
AI Vision Model (GPT-4-Vision)
    ↓ JSON with 8 scores + recommendations
OpenRouter Service
    ↓
ImageAnalysisResult Model
    ↓
History Service (Save)
    ↓
API Response
    ↓
Desktop UI (Charts & Display)
```

### Parser Flow

```
User Input URL / Auto Parse (Desktop)
    ↓
API Client (Desktop)
    ↓ HTTP POST /api/parse/url or /api/parse/auto
Backend API (Flask)
    ↓
Selenium Parser Service
    ↓ Initialize Chrome WebDriver
    ↓ Navigate to URL
    ↓ Wait for page load
Competitor Website
    ↓ HTML + JavaScript
Selenium Parser
    ↓ Extract metadata (BeautifulSoup)
    ↓ Detect tech stack (JS execution)
    ↓ Take screenshot
    ↓ Save to data/screenshots/
ParserResult Model
    ↓
History Service (Save)
    ↓
API Response
    ↓
Desktop UI (Display)
```

## Database Design

### History Storage (JSON)

```json
{
  "id": "20231217103000123456",
  "type": "text_analysis|image_analysis|parser",
  "timestamp": "2023-12-17T10:30:00",
  "data": {
    // Type-specific data
  }
}
```

**Text Analysis Entry:**
```json
{
  "id": "20231217103000123456",
  "type": "text_analysis",
  "timestamp": "2023-12-17T10:30:00",
  "data": {
    "content": "Original text...",
    "model": "anthropic/claude-3-haiku",
    "analysis": {
      "main_topics": ["topic1"],
      "target_audience": "...",
      "tone": "...",
      "strengths": [],
      "weaknesses": [],
      "recommendations": []
    }
  }
}
```

**Image Analysis Entry:**
```json
{
  "id": "20231217103100234567",
  "type": "image_analysis",
  "timestamp": "2023-12-17T10:31:00",
  "data": {
    "image_path": "/tmp/image.jpg",
    "model": "openai/gpt-4-vision-preview",
    "design_score": 8,
    "visual_style_score": 7,
    "typography_score": 9,
    "color_palette_score": 8,
    "composition_score": 7,
    "animation_potential": 6,
    "brand_consistency": 8,
    "emotional_impact": 7,
    "animation_recommendations": [],
    "creative_improvements": [],
    "overall_analysis": "..."
  }
}
```

## Security Considerations

### API Key Management

```
.env file (NOT in git)
    ↓
backend/config.py (loads at startup)
    ↓
OpenRouterClient (uses in requests)
```

**Security measures:**
- API keys in `.env` (gitignored)
- No keys in code
- No keys in logs
- Environment variable validation on startup

### Input Validation

```python
# backend/utils/validators.py
def validate_url(url: str) -> bool:
    # Prevent SSRF attacks
    # Only allow http/https
    # Validate format
    
def validate_image_file(file_path: str) -> Optional[str]:
    # Check file exists
    # Validate extension
    # Check file size (if needed)
    
def validate_text_content(content: str) -> Optional[str]:
    # Check length limits
    # Prevent injection attacks
```

### CORS Configuration

```python
# backend/app.py
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable for desktop app communication
```

## Performance Optimization

### Async Operations

**Desktop App:**
- All API calls in background threads (QThread)
- UI remains responsive during long operations
- Progress indicators for user feedback

```python
class AnalysisWorker(QThread):
    """Non-blocking API calls"""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    
    def run(self):
        # API call in background
        result = self.api_client.analyze_text(self.content)
        self.finished.emit(result)
```

### Caching Strategy

**History Cache:**
- In-memory cache for recent history
- Lazy loading from JSON file
- Max items limit (1000 by default)

**Selenium:**
- Reuse WebDriver instances where possible
- Headless mode for faster execution
- Configurable timeouts

### Resource Management

**Image Handling:**
- Temporary files cleaned up after upload
- Base64 encoding for API transmission
- Image preview scaled to reasonable size

**Parser:**
- Screenshots saved to disk
- Configurable screenshot directory
- Old screenshots manually managed

## Error Handling Strategy

### Backend Error Handling

```python
try:
    # Operation
    result = service.analyze(data)
    return jsonify({'success': True, 'result': result})
    
except ValidationError as e:
    # Client error (4xx)
    return jsonify({'error': str(e)}), 400
    
except APIError as e:
    # External service error (5xx)
    return jsonify({'error': str(e)}), 500
    
except Exception as e:
    # Unexpected error
    logger.exception("Unexpected error")
    return jsonify({'error': 'Internal server error'}), 500
```

### Desktop Error Handling

```python
try:
    # API call
    result = self.api_client.analyze_text(content)
    self.on_success(result)
    
except requests.ConnectionError:
    # Backend not running
    QMessageBox.warning(self, "Ошибка", "Backend недоступен")
    
except requests.Timeout:
    # Request timeout
    QMessageBox.warning(self, "Ошибка", "Превышено время ожидания")
    
except Exception as e:
    # General error
    QMessageBox.critical(self, "Ошибка", str(e))
```

## Testing Strategy

### Unit Tests (Not Implemented, but Recommended)

```python
# tests/test_openrouter_service.py
def test_analyze_text():
    client = OpenRouterClient(api_key, base_url)
    result = client.analyze_text("Test content", model)
    assert 'analysis' in result

# tests/test_parser_service.py
def test_parse_url():
    parser = SeleniumParser()
    result = parser.parse_url("https://example.com")
    assert result.success
    assert result.title
```

### Integration Tests

```python
# tests/test_api.py
def test_text_analysis_endpoint():
    response = requests.post(
        'http://localhost:5000/api/analyze/text',
        json={'content': 'Test'}
    )
    assert response.status_code == 200
    assert 'result' in response.json()
```

### Manual Testing Checklist

- [ ] Text analysis with various content lengths
- [ ] Image analysis with different formats
- [ ] Parser with different websites
- [ ] History operations (add, view, delete)
- [ ] Error scenarios (invalid input, network errors)
- [ ] UI responsiveness during long operations

## Deployment Architecture

### Development Environment

```
Developer Machine
├── Backend (localhost:5000)
│   └── Python virtual environment
├── Desktop App (GUI)
│   └── Direct connection to localhost
└── Data files (local filesystem)
```

### Production Build

```
End User Machine
├── Backend (localhost:5000)
│   ├── Started manually
│   └── .env configuration
└── Desktop App (CompetitorMonitor.exe)
    └── Packaged with PyInstaller
```

## Future Architecture Improvements

### Potential Enhancements

1. **Database Migration**
   - SQLite for structured history
   - Better query performance
   - Concurrent access support

2. **Microservices**
   - Separate AI service
   - Separate parser service
   - Better scalability

3. **Cloud Integration**
   - Cloud-based history sync
   - Shared analysis results
   - Team collaboration

4. **Scheduled Tasks**
   - Automated periodic parsing
   - Email notifications
   - Change detection

5. **Advanced Caching**
   - Redis for session storage
   - API response caching
   - Reduced API calls

## Technology Choices Rationale

### Why Flask?
- Lightweight and simple
- Perfect for REST APIs
- Easy to understand and maintain
- Minimal overhead

### Why PyQt6?
- Modern Qt version
- Cross-platform support
- Rich widget set
- Professional UI capabilities

### Why OpenRouter?
- Multiple AI models in one API
- Cost-effective
- No direct OpenAI/Anthropic accounts needed
- Easy model switching

### Why Selenium?
- Full JavaScript support
- Real browser rendering
- Screenshot capabilities
- Complex page interactions

### Why JSON for Storage?
- Simple and portable
- No database setup required
- Easy to backup
- Human-readable

---

This architecture provides a solid foundation for a scalable, maintainable competitive analysis tool. 🏗️

