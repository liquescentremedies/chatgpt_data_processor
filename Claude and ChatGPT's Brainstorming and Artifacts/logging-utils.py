#!/usr/bin/env python3
"""
Logging Utilities for ChatGPT Data Processor

This module provides centralized logging configuration with neurodivergent-friendly
error formatting and standardized logging patterns.
"""

import logging
import os
import sys
import traceback
import datetime
from typing import Optional, Dict, Any, List

# Default log directory
LOG_DIR = "logs"

# Global logger registry to avoid duplicate configuration
_loggers: Dict[str, logging.Logger] = {}

def setup_logger(
    name: str,
    log_level: int = logging.INFO,
    log_file: Optional[str] = None,
    console: bool = True,
    formatter: Optional[logging.Formatter] = None
) -> logging.Logger:
    """
    Set up a logger with standardized configuration.
    
    Args:
        name: Logger name
        log_level: Logging level (default: INFO)
        log_file: Path to log file (default: None)
        console: Whether to log to console (default: True)
        formatter: Custom formatter (default: None)
        
    Returns:
        Configured logger
    """
    # Return existing logger if already configured
    if name in _loggers:
        return _loggers[name]
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(log_level)
    
    # Create formatter if not provided
    if formatter is None:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    # Add file handler if log_file is specified
    if log_file:
        # Ensure log directory exists
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    # Add console handler if console is True
    if console:
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # Store in registry
    _loggers[name] = logger
    
    return logger

def get_logger(name: str) -> logging.Logger:
    """
    Get a configured logger by name, creating it if it doesn't exist.
    
    Args:
        name: Logger name
        
    Returns:
        Logger instance
    """
    if name in _loggers:
        return _loggers[name]
    
    # Create default log file path based on name
    if not os.path.exists(LOG_DIR):
        os.makedirs(LOG_DIR)
    
    log_file = os.path.join(LOG_DIR, f"{name}.log")
    
    return setup_logger(name, log_file=log_file)

def log_exception(logger: logging.Logger, exception: Exception, context: Optional[Dict[str, Any]] = None):
    """
    Log an exception with detailed context information.
    
    Args:
        logger: Logger to use
        exception: Exception to log
        context: Additional context information
    """
    exc_type, exc_value, exc_traceback = sys.exc_info()
    
    # Format the exception details
    exception_details = {
        'exception_type': exc_type.__name__ if exc_type else type(exception).__name__,
        'exception_message': str(exception),
        'traceback': traceback.format_exc(),
        'timestamp': datetime.datetime.now().isoformat()
    }
    
    # Add additional context if provided
    if context:
        exception_details['context'] = context
    
    # Log the exception
    logger.error(
        f"Exception: {exception_details['exception_type']} - {exception_details['exception_message']}\n"
        f"Context: {context}\n"
        f"Traceback: {traceback.format_exc()}"
    )

def create_neurodivergent_friendly_error(
    error_message: str,
    suggestions: List[str] = None,
    steps_to_fix: List[str] = None
) -> str:
    """
    Create a neurodivergent-friendly error message with clear structure.
    
    Args:
        error_message: The main error message
        suggestions: List of suggestions to fix the issue
        steps_to_fix: Step-by-step instructions to fix the issue
        
    Returns:
        Formatted error message
    """
    message_parts = [f"ERROR: {error_message}"]
    
    if suggestions:
        message_parts.append("\nPossible causes:")
        for i, suggestion in enumerate(suggestions, 1):
            message_parts.append(f"  {i}. {suggestion}")
    
    if steps_to_fix:
        message_parts.append("\nSteps to fix:")
        for i, step in enumerate(steps_to_fix, 1):
            message_parts.append(f"  {i}. {step}")
    
    return "\n".join(message_parts)

def setup_script_logger(script_name: str) -> logging.Logger:
    """
    Set up a logger for a script with standard configuration.
    
    Args:
        script_name: Name of the script
        
    Returns:
        Configured logger
    """
    # Ensure log directory exists
    if not os.path.exists(LOG_DIR):
        os.makedirs(LOG_DIR)
    
    # Create log file name based on script name
    script_base = os.path.splitext(os.path.basename(script_name))[0]
    log_file = os.path.join(LOG_DIR, f"{script_base}.log")
    
    return setup_logger(script_base, log_file=log_file)
