"""
Pipeline package for ChatGPT Data Processor.
Provides the core processing pipeline for analyzing ChatGPT conversations.
"""

from .processor import ChatGPTProcessor, process_conversations

__all__ = ['ChatGPTProcessor', 'process_conversations']
