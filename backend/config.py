"""Configuration module for backend services."""

import os
from typing import List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Application configuration."""
    
    # OpenRouter API Configuration
    OPENROUTER_API_KEY: str = os.getenv('OPENROUTER_API_KEY', '')
    OPENROUTER_BASE_URL: str = os.getenv(
        'OPENROUTER_BASE_URL',
        'https://openrouter.ai/api/v1'
    )
    TEXT_MODEL: str = os.getenv('TEXT_MODEL', 'anthropic/claude-3-haiku')
    VISION_MODEL: str = os.getenv('VISION_MODEL', 'anthropic/claude-3.5-sonnet')
    
    # Flask Configuration
    FLASK_HOST: str = os.getenv('FLASK_HOST', '127.0.0.1')
    FLASK_PORT: int = int(os.getenv('FLASK_PORT', 5000))
    DEBUG: bool = os.getenv('DEBUG', 'False').lower() == 'true'
    
    # Parser Configuration
    HEADLESS: bool = os.getenv('HEADLESS', 'True').lower() == 'true'
    SCREENSHOT_DIR: str = os.getenv('SCREENSHOT_DIR', 'data/screenshots')
    PARSE_TIMEOUT: int = int(os.getenv('PARSE_TIMEOUT', 90))  # Увеличен до 90 сек
    
    # History Configuration
    HISTORY_FILE: str = os.getenv('HISTORY_FILE', 'data/history.json')
    MAX_HISTORY_ITEMS: int = int(os.getenv('MAX_HISTORY_ITEMS', 1000))
    
    # Competitor URLs for auto-parsing
    COMPETITOR_URLS: List[str] = [
        "https://dzen.ru",
        "https://vc.ru",
        "https://habr.com"
    ]
    
    @classmethod
    def validate(cls) -> bool:
        """Validate required configuration."""
        if not cls.OPENROUTER_API_KEY:
            raise ValueError("OPENROUTER_API_KEY is required in .env file")
        return True


# Validate configuration on import
try:
    Config.validate()
except ValueError as e:
    print(f"⚠️  Configuration warning: {e}")

