"""Analysis result models with extended fields."""

from dataclasses import dataclass, asdict
from typing import List, Optional
from datetime import datetime
import json


@dataclass
class TextAnalysisResult:
    """Result of text content analysis."""
    
    content: str
    model: str
    analysis: dict
    timestamp: str
    
    @classmethod
    def create(cls, content: str, model: str, analysis: dict):
        """Create new text analysis result."""
        return cls(
            content=content,
            model=model,
            analysis=analysis,
            timestamp=datetime.now().isoformat()
        )
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class ImageAnalysisResult:
    """Result of image analysis with extended creative metrics."""
    
    image_path: str
    model: str
    
    # Extended scoring fields (0-10)
    design_score: int
    visual_style_score: int
    typography_score: int
    color_palette_score: int
    composition_score: int
    animation_potential: int
    brand_consistency: int
    emotional_impact: int
    
    # Recommendations
    animation_recommendations: List[str]
    creative_improvements: List[str]
    
    # Additional analysis
    overall_analysis: Optional[str] = None
    
    timestamp: str = None
    
    def __post_init__(self):
        """Set timestamp if not provided."""
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()
    
    @classmethod
    def from_api_response(cls, image_path: str, model: str, response: dict):
        """Create from OpenRouter API response."""
        return cls(
            image_path=image_path,
            model=model,
            design_score=response.get('design_score', 0),
            visual_style_score=response.get('visual_style_score', 0),
            typography_score=response.get('typography_score', 0),
            color_palette_score=response.get('color_palette_score', 0),
            composition_score=response.get('composition_score', 0),
            animation_potential=response.get('animation_potential', 0),
            brand_consistency=response.get('brand_consistency', 0),
            emotional_impact=response.get('emotional_impact', 0),
            animation_recommendations=response.get('animation_recommendations', []),
            creative_improvements=response.get('creative_improvements', []),
            overall_analysis=response.get('overall_analysis')
        )
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)
    
    def get_average_score(self) -> float:
        """Calculate average score across all metrics."""
        scores = [
            self.design_score,
            self.visual_style_score,
            self.typography_score,
            self.color_palette_score,
            self.composition_score,
            self.animation_potential,
            self.brand_consistency,
            self.emotional_impact
        ]
        return sum(scores) / len(scores)


class AnalysisResultEncoder(json.JSONEncoder):
    """JSON encoder for analysis results."""
    
    def default(self, obj):
        if isinstance(obj, (TextAnalysisResult, ImageAnalysisResult)):
            return obj.to_dict()
        return super().default(obj)

