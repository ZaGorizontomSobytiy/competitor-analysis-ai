"""Data validation utilities."""

from typing import Optional
import re
from pathlib import Path


def validate_url(url: str) -> bool:
    """Validate URL format.
    
    Args:
        url: URL string to validate
        
    Returns:
        True if valid URL, False otherwise
    """
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
        r'localhost|'  # localhost
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # or IP
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    return bool(url_pattern.match(url))


def validate_image_file(file_path: str) -> Optional[str]:
    """Validate image file exists and has valid format.
    
    Args:
        file_path: Path to image file
        
    Returns:
        Error message if invalid, None if valid
    """
    path = Path(file_path)
    
    if not path.exists():
        return f"File not found: {file_path}"
    
    if not path.is_file():
        return f"Not a file: {file_path}"
    
    valid_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp'}
    if path.suffix.lower() not in valid_extensions:
        return f"Invalid image format. Supported: {', '.join(valid_extensions)}"
    
    return None


def validate_text_content(content: str, min_length: int = 10, max_length: int = 50000) -> Optional[str]:
    """Validate text content.
    
    Args:
        content: Text content to validate
        min_length: Minimum content length
        max_length: Maximum content length
        
    Returns:
        Error message if invalid, None if valid
    """
    if not content or not content.strip():
        return "Content cannot be empty"
    
    content_length = len(content.strip())
    
    if content_length < min_length:
        return f"Content too short (minimum {min_length} characters)"
    
    if content_length > max_length:
        return f"Content too long (maximum {max_length} characters)"
    
    return None

