"""Flask application for Competitor Monitor API."""

from flask import Flask, request, jsonify
from flask_cors import CORS
from pathlib import Path
import tempfile
import os
import sys

# Add backend directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from backend.config import Config
from backend.services import OpenRouterClient, SeleniumParser, AutoParser, HistoryService
from backend.models import TextAnalysisResult, ImageAnalysisResult
from backend.utils.validators import validate_url, validate_image_file, validate_text_content


# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for desktop app

# Initialize services
openrouter_client = OpenRouterClient(
    api_key=Config.OPENROUTER_API_KEY,
    base_url=Config.OPENROUTER_BASE_URL
)

selenium_parser = SeleniumParser(
    headless=Config.HEADLESS,
    timeout=Config.PARSE_TIMEOUT,
    screenshot_dir=Config.SCREENSHOT_DIR
)

history_service = HistoryService(
    history_file=Config.HISTORY_FILE,
    max_items=Config.MAX_HISTORY_ITEMS
)


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'ok',
        'message': 'Competitor Monitor API is running'
    })


@app.route('/api/analyze/text', methods=['POST'])
def analyze_text():
    """Analyze text content using OpenRouter AI.
    
    Expected JSON body:
    {
        "content": "text to analyze",
        "model": "anthropic/claude-3-haiku" (optional)
    }
    
    Returns:
        JSON with analysis results
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        content = data.get('content', '')
        model = data.get('model', Config.TEXT_MODEL)
        
        # Validate content
        validation_error = validate_text_content(content)
        if validation_error:
            return jsonify({'error': validation_error}), 400
        
        # Analyze content
        analysis = openrouter_client.analyze_text(content, model)
        
        # Create result
        result = TextAnalysisResult.create(content, model, analysis)
        
        # Add to history
        history_service.add_entry('text_analysis', result.to_dict())
        
        return jsonify({
            'success': True,
            'result': result.to_dict()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/analyze/image', methods=['POST'])
def analyze_image():
    """Analyze image with extended creative metrics.
    
    Expected: multipart/form-data with 'image' file
    Optional: 'model' parameter
    
    Returns:
        JSON with analysis results including 8 scores and recommendations
    """
    try:
        # Check if image file is present
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        image_file = request.files['image']
        
        if image_file.filename == '':
            return jsonify({'error': 'Empty filename'}), 400
        
        # Get model parameter
        model = request.form.get('model', Config.VISION_MODEL)
        
        # Save image to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(image_file.filename).suffix) as tmp_file:
            image_file.save(tmp_file.name)
            tmp_path = tmp_file.name
        
        try:
            # Validate image file
            validation_error = validate_image_file(tmp_path)
            if validation_error:
                return jsonify({'error': validation_error}), 400
            
            # Analyze image
            analysis = openrouter_client.analyze_image(tmp_path, model)
            
            # Create result
            result = ImageAnalysisResult.from_api_response(tmp_path, model, analysis)
            
            # Add to history
            history_service.add_entry('image_analysis', result.to_dict())
            
            return jsonify({
                'success': True,
                'result': result.to_dict(),
                'average_score': result.get_average_score()
            })
            
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/parse/url', methods=['POST'])
def parse_url():
    """Parse single URL with Selenium and AI analysis.
    
    Expected JSON body:
    {
        "url": "https://example.com",
        "analyze": true (optional, default: false)
    }
    
    Returns:
        JSON with parsed data and AI analysis
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        url = data.get('url', '')
        analyze = data.get('analyze', False)
        
        print(f"🔍 Parse URL: {url}, analyze={analyze}")
        
        # Validate URL
        if not validate_url(url):
            return jsonify({'error': 'Invalid URL format'}), 400
        
        # Parse URL
        result = selenium_parser.parse_url(url)
        print(f"{'✅' if result.success else '❌'} Parse result: {result.success}")
        
        # AI Analysis (if requested)
        ai_analysis = None
        if analyze and result.success:
            print(f"🤖 Starting AI analysis...")
            ai_analysis = _analyze_parsed_content(result)
            print(f"✅ AI analysis completed")
        else:
            print(f"⚠️ Skipping AI analysis (analyze={analyze}, success={result.success})")
        
        # Prepare response
        response_data = result.to_dict()
        if ai_analysis:
            response_data['ai_analysis'] = ai_analysis
        
        # Add to history
        history_service.add_entry('parser', response_data)
        
        return jsonify({
            'success': result.success,
            'result': response_data
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def _analyze_parsed_content(parse_result, skip_vision=False):
    """Analyze parsed content with AI.
    
    Args:
        parse_result: ParserResult object
        skip_vision: Skip vision analysis (default: False)
        
    Returns:
        Dictionary with AI analysis results
    """
    analysis = {}
    
    try:
        # 1. Analyze text content
        if parse_result.content:
            # Prepare comprehensive text for analysis
            text_to_analyze = f"""
URL: {parse_result.url}
Заголовок: {parse_result.title}
Описание: {parse_result.description}

Основной контент:
{parse_result.content[:2000]}

Ключевые слова: {', '.join(parse_result.keywords) if parse_result.keywords else 'Нет'}
Технологии: {', '.join(parse_result.tech_stack) if parse_result.tech_stack else 'Нет'}
"""
            
            text_analysis = openrouter_client.analyze_text(
                text_to_analyze,
                Config.TEXT_MODEL
            )
            analysis['content_analysis'] = text_analysis
        
        # 2. Analyze screenshot (if exists and not skipped)
        if not skip_vision and parse_result.screenshot_path and os.path.exists(parse_result.screenshot_path):
            try:
                image_analysis = openrouter_client.analyze_image(
                    parse_result.screenshot_path,
                    Config.VISION_MODEL
                )
                analysis['visual_analysis'] = image_analysis
            except Exception as e:
                analysis['visual_analysis'] = {'error': f'Image analysis failed: {str(e)}'}
                print(f"⚠️  Vision analysis skipped: {str(e)}")
        
        # 3. Generate competitive insights
        analysis['competitive_insights'] = _generate_competitive_insights(parse_result, analysis)
        
        return analysis
        
    except Exception as e:
        return {'error': f'AI analysis failed: {str(e)}'}


def _generate_competitive_insights(parse_result, analysis):
    """Generate competitive insights from analysis.
    
    Args:
        parse_result: ParserResult object
        analysis: Dictionary with AI analysis
        
    Returns:
        Dictionary with competitive insights
    """
    insights = {
        'url': parse_result.url,
        'parsed_at': parse_result.timestamp,
        'tech_stack': parse_result.tech_stack,
        'summary': []
    }
    
    # Add content insights
    if 'content_analysis' in analysis and analysis['content_analysis']:
        content = analysis['content_analysis']
        if 'strengths' in content:
            insights['summary'].append(f"Сильные стороны: {', '.join(content['strengths'][:3])}")
        if 'weaknesses' in content:
            insights['summary'].append(f"Слабые стороны: {', '.join(content['weaknesses'][:3])}")
        if 'recommendations' in content:
            insights['summary'].append(f"Рекомендации: {', '.join(content['recommendations'][:3])}")
    
    # Add visual insights
    if 'visual_analysis' in analysis and 'error' not in analysis['visual_analysis']:
        visual = analysis['visual_analysis']
        if 'design_score' in visual:
            insights['design_quality'] = visual['design_score']
        if 'overall_analysis' in visual:
            insights['summary'].append(f"Визуальный анализ: {visual['overall_analysis']}")
    
    return insights


@app.route('/api/parse/auto', methods=['POST'])
def parse_auto():
    """Automatically parse all configured competitor URLs.
    
    Returns:
        JSON with array of parsed results
    """
    try:
        # Create auto parser
        auto_parser = AutoParser(
            competitor_urls=Config.COMPETITOR_URLS,
            parser=selenium_parser
        )
        
        # Parse all competitors
        results = auto_parser.parse_all_competitors()
        
        # Add each result to history
        for result in results:
            history_service.add_entry('parser', result.to_dict())
        
        return jsonify({
            'success': True,
            'total': len(results),
            'results': [result.to_dict() for result in results]
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/parse/compare', methods=['POST'])
def parse_compare():
    """Compare two websites (your site vs competitor).
    
    Expected JSON body:
    {
        "our_url": "https://our-company.com",
        "competitor_url": "https://competitor.com"
    }
    
    Returns:
        JSON with comparative analysis
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        our_url = data.get('our_url', '')
        competitor_url = data.get('competitor_url', '')
        
        # Validate URLs
        if not validate_url(our_url):
            return jsonify({'error': 'Invalid URL format for our site'}), 400
        if not validate_url(competitor_url):
            return jsonify({'error': 'Invalid URL format for competitor site'}), 400
        
        # Parse both URLs
        print(f"🔍 Parsing our site: {our_url}")
        our_result = selenium_parser.parse_url(our_url)
        print(f"{'✅' if our_result.success else '❌'} Our site: {our_result.success}")
        if not our_result.success:
            print(f"❌ Error: {our_result.error if hasattr(our_result, 'error') else 'Unknown'}")
        
        print(f"🔍 Parsing competitor: {competitor_url}")
        competitor_result = selenium_parser.parse_url(competitor_url)
        print(f"{'✅' if competitor_result.success else '❌'} Competitor: {competitor_result.success}")
        if not competitor_result.success:
            print(f"❌ Error: {competitor_result.error if hasattr(competitor_result, 'error') else 'Unknown'}")
        
        if not our_result.success or not competitor_result.success:
            return jsonify({
                'error': 'Failed to parse one or both websites',
                'our_site': our_result.to_dict(),
                'competitor': competitor_result.to_dict()
            }), 500
        
        # AI Analysis of both sites (skip vision to avoid 403 errors and save credits)
        print("🤖 Analyzing our site with AI (text only)...")
        our_analysis = _analyze_parsed_content(our_result, skip_vision=True)
        
        print("🤖 Analyzing competitor with AI (text only)...")
        competitor_analysis = _analyze_parsed_content(competitor_result, skip_vision=True)
        
        # Comparative Analysis
        print("🎯 Generating comparative analysis...")
        comparison = _generate_comparative_analysis(
            our_result, our_analysis,
            competitor_result, competitor_analysis
        )
        
        result = {
            'success': True,
            'our_site': {
                **our_result.to_dict(),
                'ai_analysis': our_analysis
            },
            'competitor': {
                **competitor_result.to_dict(),
                'ai_analysis': competitor_analysis
            },
            'comparison': comparison
        }
        
        # Add to history
        history_service.add_entry('comparison', result)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def _generate_comparative_analysis(our_result, our_analysis, comp_result, comp_analysis):
    """Generate AI-powered comparative analysis.
    
    Args:
        our_result: ParserResult for our site
        our_analysis: AI analysis of our site
        comp_result: ParserResult for competitor
        comp_analysis: AI analysis of competitor
        
    Returns:
        Dictionary with comparative insights
    """
    # Prepare comparison prompt
    comparison_prompt = f"""
Проведи детальный сравнительный анализ двух сайтов как эксперт по конкурентному анализу:

**НАШ САЙТ:**
URL: {our_result.url}
Заголовок: {our_result.title}
Описание: {our_result.description}
Технологии: {', '.join(our_result.tech_stack) if our_result.tech_stack else 'Нет'}

**САЙТ КОНКУРЕНТА:**
URL: {comp_result.url}
Заголовок: {comp_result.title}
Описание: {comp_result.description}
Технологии: {', '.join(comp_result.tech_stack) if comp_result.tech_stack else 'Нет'}

Проанализируй и предоставь:

1. **Наши преимущества** - что у нас лучше чем у конкурента
2. **Преимущества конкурента** - что у них лучше чем у нас
3. **Критические отличия** - ключевые различия в подходах
4. **Технологические различия** - сравнение tech stack
5. **Рекомендации для нас** - что нужно улучшить или добавить
6. **Угрозы** - что конкурент делает хорошо и может нас обойти
7. **Возможности** - где мы можем превзойти конкурента

Ответ в JSON:
{{
    "our_advantages": ["преимущество1", "преимущество2"],
    "competitor_advantages": ["преимущество1", "преимущество2"],
    "key_differences": ["различие1", "различие2"],
    "tech_comparison": "описание технологических различий",
    "recommendations": ["рекомендация1", "рекомендация2"],
    "threats": ["угроза1", "угроза2"],
    "opportunities": ["возможность1", "возможность2"],
    "overall_verdict": "общий вывод о конкурентной позиции"
}}
"""
    
    try:
        # Get AI comparison
        comparison_result = openrouter_client.analyze_text(
            comparison_prompt,
            Config.TEXT_MODEL
        )
        
        # Add visual comparison if both have screenshots
        if (our_analysis.get('visual_analysis') and 
            comp_analysis.get('visual_analysis') and
            'error' not in our_analysis['visual_analysis'] and
            'error' not in comp_analysis['visual_analysis']):
            
            our_visual = our_analysis['visual_analysis']
            comp_visual = comp_analysis['visual_analysis']
            
            # Calculate visual scores
            visual_comparison = {
                'our_design_score': our_visual.get('design_score', 0),
                'competitor_design_score': comp_visual.get('design_score', 0),
                'our_average': sum([
                    our_visual.get('design_score', 0),
                    our_visual.get('visual_style_score', 0),
                    our_visual.get('typography_score', 0),
                    our_visual.get('color_palette_score', 0),
                    our_visual.get('composition_score', 0),
                    our_visual.get('brand_consistency', 0),
                    our_visual.get('emotional_impact', 0)
                ]) / 7,
                'competitor_average': sum([
                    comp_visual.get('design_score', 0),
                    comp_visual.get('visual_style_score', 0),
                    comp_visual.get('typography_score', 0),
                    comp_visual.get('color_palette_score', 0),
                    comp_visual.get('composition_score', 0),
                    comp_visual.get('brand_consistency', 0),
                    comp_visual.get('emotional_impact', 0)
                ]) / 7
            }
            
            comparison_result['visual_comparison'] = visual_comparison
        
        return comparison_result
        
    except Exception as e:
        return {
            'error': f'Comparison analysis failed: {str(e)}',
            'our_url': our_result.url,
            'competitor_url': comp_result.url
        }


@app.route('/api/history', methods=['GET'])
def get_history():
    """Get analysis history.
    
    Query parameters:
        - type: Filter by entry type (text_analysis, image_analysis, parser)
        - limit: Maximum number of entries to return
    
    Returns:
        JSON with history entries
    """
    try:
        entry_type = request.args.get('type')
        limit = request.args.get('limit', type=int)
        
        history = history_service.get_all(entry_type=entry_type, limit=limit)
        
        return jsonify({
            'success': True,
            'total': len(history),
            'entries': history
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/history/<entry_id>', methods=['DELETE'])
def delete_history_entry(entry_id):
    """Delete history entry by ID.
    
    Args:
        entry_id: History entry ID
    
    Returns:
        JSON with success status
    """
    try:
        deleted = history_service.delete_by_id(entry_id)
        
        if deleted:
            return jsonify({
                'success': True,
                'message': 'Entry deleted'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Entry not found'
            }), 404
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration (without sensitive data).
    
    Returns:
        JSON with configuration
    """
    return jsonify({
        'text_model': Config.TEXT_MODEL,
        'vision_model': Config.VISION_MODEL,
        'competitor_urls': Config.COMPETITOR_URLS,
        'headless': Config.HEADLESS
    })


if __name__ == '__main__':
    print("🚀 Starting Competitor Monitor API...")
    print(f"📍 Server: http://{Config.FLASK_HOST}:{Config.FLASK_PORT}")
    print(f"🤖 Text Model: {Config.TEXT_MODEL}")
    print(f"👁️  Vision Model: {Config.VISION_MODEL}")
    print(f"🕷️  Competitor URLs: {len(Config.COMPETITOR_URLS)}")
    
    app.run(
        host=Config.FLASK_HOST,
        port=Config.FLASK_PORT,
        debug=Config.DEBUG
    )

