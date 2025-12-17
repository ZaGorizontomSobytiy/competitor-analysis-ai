# API Documentation

Competitor Monitor REST API documentation.

## Base URL

```
http://127.0.0.1:5000/api
```

## Authentication

OpenRouter API key is configured in backend `.env` file. No authentication required for API endpoints.

## Endpoints

### Health Check

Check if API is running.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "ok",
  "message": "Competitor Monitor API is running"
}
```

---

### Analyze Text

Analyze text content using AI.

**Endpoint:** `POST /analyze/text`

**Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "content": "Text content to analyze",
  "model": "anthropic/claude-3-haiku"
}
```

**Parameters:**
- `content` (string, required): Text content to analyze (10-50000 characters)
- `model` (string, optional): AI model to use. Default: from config

**Response:**
```json
{
  "success": true,
  "result": {
    "content": "Original text...",
    "model": "anthropic/claude-3-haiku",
    "analysis": {
      "main_topics": ["topic1", "topic2"],
      "target_audience": "Description",
      "tone": "Professional, friendly",
      "strengths": ["strength1", "strength2"],
      "weaknesses": ["weakness1", "weakness2"],
      "recommendations": ["recommendation1", "recommendation2"]
    },
    "timestamp": "2023-12-17T10:30:00"
  }
}
```

**Error Response:**
```json
{
  "error": "Error message"
}
```

---

### Analyze Image

Analyze image with extended creative metrics.

**Endpoint:** `POST /analyze/image`

**Headers:**
```
Content-Type: multipart/form-data
```

**Request Body:**
- `image` (file, required): Image file (png, jpg, jpeg, gif, webp, bmp)
- `model` (string, optional): Vision model to use

**Response:**
```json
{
  "success": true,
  "result": {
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
    "animation_recommendations": [
      "Add smooth header animation",
      "Implement hover effects on buttons",
      "Use parallax for background elements"
    ],
    "creative_improvements": [
      "Increase contrast of key elements",
      "Add more white space",
      "Use more modern font"
    ],
    "overall_analysis": "Design shows professional approach...",
    "timestamp": "2023-12-17T10:30:00"
  },
  "average_score": 7.5
}
```

**Scores Range:** 0-10 for each metric

---

### Parse URL

Parse single URL with Selenium.

**Endpoint:** `POST /parse/url`

**Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "url": "https://example.com"
}
```

**Parameters:**
- `url` (string, required): URL to parse (must start with http:// or https://)

**Response:**
```json
{
  "success": true,
  "result": {
    "url": "https://example.com",
    "timestamp": "2023-12-17T10:30:00",
    "title": "Page Title",
    "description": "Page description",
    "keywords": ["keyword1", "keyword2"],
    "og_title": "Open Graph Title",
    "og_description": "OG Description",
    "og_image": "https://example.com/image.jpg",
    "main_content": "Main page content...",
    "headings": ["Heading 1", "Heading 2"],
    "tech_stack": ["React", "Google Analytics"],
    "screenshot_path": "data/screenshots/example_com_20231217_103000.png",
    "success": true
  }
}
```

**Error Response:**
```json
{
  "success": false,
  "result": {
    "url": "https://example.com",
    "timestamp": "2023-12-17T10:30:00",
    "success": false,
    "error": "Timeout error"
  }
}
```

---

### Auto Parse Competitors

Automatically parse all configured competitor URLs.

**Endpoint:** `POST /parse/auto`

**Response:**
```json
{
  "success": true,
  "total": 3,
  "results": [
    {
      "url": "https://dzen.ru",
      "title": "Дзен",
      "success": true,
      ...
    },
    {
      "url": "https://vc.ru",
      "title": "VC.RU",
      "success": true,
      ...
    },
    {
      "url": "https://habr.com",
      "title": "Habr",
      "success": true,
      ...
    }
  ]
}
```

**Competitor URLs** are configured in `backend/config.py`:
```python
COMPETITOR_URLS: List[str] = [
    "https://dzen.ru",
    "https://vc.ru",
    "https://habr.com"
]
```

---

### Get History

Get analysis history.

**Endpoint:** `GET /history`

**Query Parameters:**
- `type` (string, optional): Filter by type (`text_analysis`, `image_analysis`, `parser`)
- `limit` (integer, optional): Maximum number of entries to return

**Examples:**
```
GET /history
GET /history?type=text_analysis
GET /history?type=image_analysis&limit=50
```

**Response:**
```json
{
  "success": true,
  "total": 10,
  "entries": [
    {
      "id": "20231217103000123456",
      "type": "text_analysis",
      "timestamp": "2023-12-17T10:30:00",
      "data": {
        "content": "Text...",
        "analysis": {...}
      }
    },
    {
      "id": "20231217103100234567",
      "type": "image_analysis",
      "timestamp": "2023-12-17T10:31:00",
      "data": {
        "design_score": 8,
        ...
      }
    }
  ]
}
```

---

### Delete History Entry

Delete history entry by ID.

**Endpoint:** `DELETE /history/{entry_id}`

**Parameters:**
- `entry_id` (string, required): History entry ID

**Example:**
```
DELETE /history/20231217103000123456
```

**Response:**
```json
{
  "success": true,
  "message": "Entry deleted"
}
```

**Error Response (404):**
```json
{
  "success": false,
  "message": "Entry not found"
}
```

---

### Get Configuration

Get current backend configuration (without sensitive data).

**Endpoint:** `GET /config`

**Response:**
```json
{
  "text_model": "anthropic/claude-3-haiku",
  "vision_model": "openai/gpt-4-vision-preview",
  "competitor_urls": [
    "https://dzen.ru",
    "https://vc.ru",
    "https://habr.com"
  ],
  "headless": true
}
```

---

## Error Handling

All endpoints return errors in the following format:

```json
{
  "error": "Error description"
}
```

**Common HTTP Status Codes:**
- `200` - Success
- `400` - Bad Request (invalid input)
- `404` - Not Found
- `500` - Internal Server Error

## Rate Limiting

No rate limiting is currently implemented. Be mindful of:
- OpenRouter API rate limits
- Selenium parsing can be slow (30+ seconds per URL)

## Examples

### cURL

**Text Analysis:**
```bash
curl -X POST http://127.0.0.1:5000/api/analyze/text \
  -H "Content-Type: application/json" \
  -d '{"content": "Amazing product description here"}'
```

**Image Analysis:**
```bash
curl -X POST http://127.0.0.1:5000/api/analyze/image \
  -F "image=@/path/to/image.jpg"
```

**Parse URL:**
```bash
curl -X POST http://127.0.0.1:5000/api/parse/url \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

**Auto Parse:**
```bash
curl -X POST http://127.0.0.1:5000/api/parse/auto
```

**Get History:**
```bash
curl http://127.0.0.1:5000/api/history?type=text_analysis&limit=10
```

### Python

```python
import requests

# Text analysis
response = requests.post(
    'http://127.0.0.1:5000/api/analyze/text',
    json={'content': 'Text to analyze'}
)
result = response.json()

# Image analysis
with open('image.jpg', 'rb') as f:
    response = requests.post(
        'http://127.0.0.1:5000/api/analyze/image',
        files={'image': f}
    )
result = response.json()

# Parse URL
response = requests.post(
    'http://127.0.0.1:5000/api/parse/url',
    json={'url': 'https://example.com'}
)
result = response.json()
```

### JavaScript

```javascript
// Text analysis
const response = await fetch('http://127.0.0.1:5000/api/analyze/text', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    content: 'Text to analyze'
  })
});
const result = await response.json();

// Image analysis
const formData = new FormData();
formData.append('image', fileInput.files[0]);

const response = await fetch('http://127.0.0.1:5000/api/analyze/image', {
  method: 'POST',
  body: formData
});
const result = await response.json();
```

## Notes

- All timestamps are in ISO 8601 format
- History is stored in `data/history.json`
- Screenshots are saved in `data/screenshots/`
- Maximum history items: 1000 (configurable in `.env`)

