"""Data models for backend."""

from .analysis_result import (
    TextAnalysisResult,
    ImageAnalysisResult,
    AnalysisResultEncoder
)
from .parser_result import ParserResult, ParserResultEncoder

__all__ = [
    'TextAnalysisResult',
    'ImageAnalysisResult',
    'AnalysisResultEncoder',
    'ParserResult',
    'ParserResultEncoder'
]

