"""
Core package for ChatGPT Data Processor.
Provides functionality for processing and analyzing ChatGPT conversations
with a focus on neurodivergent patterns.
"""

from .utils import setup_logging, DatabaseManager, ConfigManager
from .pipeline.processor import ChatGPTProcessor, process_conversations
from .analyzer.pattern_analyzer import PatternAnalyzer, analyze_conversation_patterns

__all__ = [
    'setup_logging',
    'DatabaseManager',
    'ConfigManager',
    'ChatGPTProcessor',
    'process_conversations',
    'PatternAnalyzer',
    'analyze_conversation_patterns'
]
