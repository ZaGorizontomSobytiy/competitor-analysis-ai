"""Parser result models."""

from dataclasses import dataclass, asdict, field
from typing import List, Optional
from datetime import datetime
import json


@dataclass
class ParserResult:
    """Result of web page parsing."""
    
    url: str
    timestamp: str
    
    # Page metadata
    title: Optional[str] = None
    description: Optional[str] = None
    keywords: List[str] = field(default_factory=list)
    
    # Open Graph data
    og_title: Optional[str] = None
    og_description: Optional[str] = None
    og_image: Optional[str] = None
    
    # Content
    main_content: Optional[str] = None
    headings: List[str] = field(default_factory=list)
    
    # Technical
    tech_stack: List[str] = field(default_factory=list)
    
    # Screenshot
    screenshot_path: Optional[str] = None
    
    # Status
    success: bool = True
    error: Optional[str] = None
    
    def __post_init__(self):
        """Initialize timestamp if not provided."""
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()
    
    @classmethod
    def create_success(
        cls,
        url: str,
        title: str = None,
        description: str = None,
        **kwargs
    ):
        """Create successful parser result."""
        return cls(
            url=url,
            title=title,
            description=description,
            timestamp=datetime.now().isoformat(),
            success=True,
            **kwargs
        )
    
    @classmethod
    def create_error(cls, url: str, error: str):
        """Create error parser result."""
        return cls(
            url=url,
            timestamp=datetime.now().isoformat(),
            success=False,
            error=error
        )
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)


class ParserResultEncoder(json.JSONEncoder):
    """JSON encoder for parser results."""
    
    def default(self, obj):
        if isinstance(obj, ParserResult):
            return obj.to_dict()
        return super().default(obj)

