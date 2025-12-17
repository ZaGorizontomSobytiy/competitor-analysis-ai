"""OpenRouter API integration service."""

from openai import OpenAI
import json
import base64
from typing import Dict, Optional
from pathlib import Path


class PromptBuilder:
    """Builder for AI prompts with extended creative analysis fields."""
    
    @staticmethod
    def build_text_prompt(content: str) -> str:
        """Build prompt for text content analysis."""
        return f"""
Проанализируй следующий текстовый контент как маркетинговый эксперт:

КОНТЕНТ:
{content}

Проведи детальный анализ и предоставь:
1. Основные темы и идеи
2. Целевая аудитория
3. Тон и стиль коммуникации
4. Сильные и слабые стороны
5. Рекомендации по улучшению

Ответ предоставь в JSON формате:
{{
    "main_topics": ["тема1", "тема2"],
    "target_audience": "описание",
    "tone": "описание тона",
    "strengths": ["сильная сторона1", "сильная сторона2"],
    "weaknesses": ["слабость1", "слабость2"],
    "recommendations": ["рекомендация1", "рекомендация2"]
}}
"""
    
    @staticmethod
    def build_image_prompt() -> str:
        """Build prompt for image analysis with extended creative metrics."""
        return """
Проанализируй это изображение как профессиональный креативный дизайнер и оцени по 10-балльной шкале следующие аспекты:

ОЦЕНКИ (каждая от 0 до 10):
1. **design_score**: Общее качество дизайна и профессионализм исполнения
2. **visual_style_score**: Уникальность и выразительность визуального стиля
3. **typography_score**: Качество типографики (шрифты, читаемость, иерархия)
4. **color_palette_score**: Гармония цветовой палитры и цветовых сочетаний
5. **composition_score**: Композиция, баланс элементов, визуальная иерархия
6. **animation_potential**: Потенциал для анимации и динамических эффектов
7. **brand_consistency**: Соответствие современным брендинговым трендам
8. **emotional_impact**: Эмоциональное воздействие на зрителя

РЕКОМЕНДАЦИИ:
- **animation_recommendations**: Предложи 3-5 конкретных идей для анимации элементов
- **creative_improvements**: Предложи 3-5 креативных улучшений дизайна

ДОПОЛНИТЕЛЬНО:
- **overall_analysis**: Общий вывод и ключевые инсайты (2-3 предложения)

ВАЖНО: Ответ предоставь СТРОГО в JSON формате без дополнительного текста:
{
    "design_score": 8,
    "visual_style_score": 7,
    "typography_score": 9,
    "color_palette_score": 8,
    "composition_score": 7,
    "animation_potential": 6,
    "brand_consistency": 8,
    "emotional_impact": 7,
    "animation_recommendations": [
        "Добавить плавную анимацию появления заголовка",
        "Реализовать hover-эффекты для кнопок",
        "Использовать параллакс для фоновых элементов"
    ],
    "creative_improvements": [
        "Усилить контраст ключевых элементов",
        "Добавить больше белого пространства",
        "Использовать более современный шрифт"
    ],
    "overall_analysis": "Дизайн демонстрирует профессиональный подход..."
}
"""


class OpenRouterClient:
    """Client for OpenRouter API with text and vision support."""
    
    def __init__(self, api_key: str, base_url: str):
        """Initialize OpenRouter client.
        
        Args:
            api_key: OpenRouter API key
            base_url: Base URL for OpenRouter API
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        
        # Initialize OpenAI client with OpenRouter endpoint (tested approach)
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            default_headers={
                'HTTP-Referer': 'https://github.com/competitor-analysis-ai',
                'X-Title': 'Competitor Monitor'
            }
        )
    
    def analyze_text(self, content: str, model: str) -> Dict:
        """Analyze text content.
        
        Args:
            content: Text content to analyze
            model: Model to use for analysis
            
        Returns:
            Analysis result as dictionary
        """
        prompt = PromptBuilder.build_text_prompt(content)
        
        try:
            # Use OpenAI SDK (tested approach)
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            content_text = response.choices[0].message.content
            
            # Try to parse JSON from response
            try:
                # Remove markdown code blocks if present
                if '```json' in content_text:
                    content_text = content_text.split('```json')[1].split('```')[0]
                elif '```' in content_text:
                    content_text = content_text.split('```')[1].split('```')[0]
                
                analysis = json.loads(content_text.strip())
            except json.JSONDecodeError:
                # If JSON parsing fails, return raw text
                analysis = {'raw_response': content_text}
            
            return analysis
            
        except Exception as e:
            raise Exception(f"OpenRouter API error: {str(e)}")
    
    def analyze_image(self, image_path: str, model: str) -> Dict:
        """Analyze image with extended creative metrics.
        
        Args:
            image_path: Path to image file
            model: Vision model to use
            
        Returns:
            Analysis result with all creative metrics
        """
        # Read and encode image
        image_data = self._encode_image(image_path)
        
        # Determine image format
        image_format = Path(image_path).suffix.lower().replace('.', '')
        if image_format == 'jpg':
            image_format = 'jpeg'
        
        prompt = PromptBuilder.build_image_prompt()
        
        try:
            # Use OpenAI SDK (tested approach)
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {
                        'role': 'user',
                        'content': [
                            {
                                'type': 'text',
                                'text': prompt
                            },
                            {
                                'type': 'image_url',
                                'image_url': {
                                    'url': f'data:image/{image_format};base64,{image_data}'
                                }
                            }
                        ]
                    }
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            content_text = response.choices[0].message.content
            
            # Parse JSON response
            try:
                # Remove markdown code blocks if present
                if '```json' in content_text:
                    content_text = content_text.split('```json')[1].split('```')[0]
                elif '```' in content_text:
                    content_text = content_text.split('```')[1].split('```')[0]
                
                analysis = json.loads(content_text.strip())
                
                # Validate all required fields are present
                required_fields = [
                    'design_score', 'visual_style_score', 'typography_score',
                    'color_palette_score', 'composition_score', 'animation_potential',
                    'brand_consistency', 'emotional_impact',
                    'animation_recommendations', 'creative_improvements'
                ]
                
                for field in required_fields:
                    if field not in analysis:
                        analysis[field] = 0 if 'score' in field or 'potential' in field else []
                
                return analysis
                
            except json.JSONDecodeError as e:
                raise Exception(f"Failed to parse AI response as JSON: {str(e)}")
            
        except Exception as e:
            raise Exception(f"OpenRouter API error: {str(e)}")
    
    def _encode_image(self, image_path: str) -> str:
        """Encode image to base64.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Base64 encoded image string
        """
        with open(image_path, 'rb') as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

