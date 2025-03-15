#!/usr/bin/env python3
"""
Configuration Utilities for ChatGPT Data Processor

This module provides centralized configuration management with support
for different environments and configuration validation.
"""

import os
import json
import logging
from typing import Any, Dict, List, Optional, Union, TypeVar, Generic

# Setup logging
logger = logging.getLogger("chatgpt_config")

# Type for configuration values
T = TypeVar('T')

class ConfigurationError(Exception):
    """Exception raised for configuration errors."""
    pass

class Configuration:
    """Configuration manager for ChatGPT Data Processor."""
    
    def __init__(self, config_file: Optional[str] = None):
        """
        Initialize configuration.
        
        Args:
            config_file: Path to configuration file (default: None)
        """
        self._config: Dict[str, Any] = {}
        self._config_file = config_file or 'config.json'
        
        # Load configuration
        self.load_config()
        
        # Set sensible defaults
        self._set_defaults()
    
    def load_config(self) -> bool:
        """
        Load configuration from file.
        
        Returns:
            True if successful, False otherwise
        """
        # Check if config file exists
        if not os.path.exists(self._config_file):
            logger.warning(f"Configuration file not found: {self._config_file}")
            return False
        
        try:
            with open(self._config_file, 'r') as f:
                self._config = json.load(f)
            
            logger.info(f"Loaded configuration from {self._config_file}")
            return True
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
            return False
    
    def save_config(self) -> bool:
        """
        Save configuration to file.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create directory if it doesn't exist
            config_dir = os.path.dirname(self._config_file)
            if config_dir and not os.path.exists(config_dir):
                os.makedirs(config_dir)
            
            with open(self._config_file, 'w') as f:
                json.dump(self._config, f, indent=2)
            
            logger.info(f"Saved configuration to {self._config_file}")
            return True
        except Exception as e:
            logger.error(f"Error saving configuration: {e}")
            return False
    
    def get(self, key: str, default: Optional[T] = None) -> Union[T, Any]:
        """
        Get a configuration value.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        # Handle nested keys (dot notation)
        if '.' in key:
            parts = key.split('.')
            value = self._config
            
            for part in parts:
                if isinstance(value, dict) and part in value:
                    value = value[part]
                else:
                    return default
            
            return value
        
        return self._config.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """
        Set a configuration value.
        
        Args:
            key: Configuration key
            value: Configuration value
        """
        # Handle nested keys (dot notation)
        if '.' in key:
            parts = key.split('.')
            config = self._config
            
            # Navigate to the nested dictionary
            for part in parts[:-1]:
                if part not in config:
                    config[part] = {}
                elif not isinstance(config[part], dict):
                    config[part] = {}
                
                config = config[part]
            
            # Set the value in the nested dictionary
            config[parts[-1]] = value
        else:
            self._config[key] = value
    
    def _set_defaults(self) -> None:
        """Set default configuration values."""
        defaults = {
            'database': {
                'files_db': 'CHATGPT_files.db',
                'dialogue_db': 'dialogueEXP2.db',
                'search_index_db': 'chatgpt_search_index.db',
                'summary_db': 'summaries.db',
                'enhanced_db': 'enhanced_chatgpt.db',
                'backup_dir': 'backups'
            },
            'logging': {
                'level': 'INFO',
                'log_dir': 'logs',
                'console': True,
                'file': True
            },
            'web': {
                'host': '0.0.0.0',
                'port': 5000,
                'debug': False,
                'static_dir': 'static',
                'templates_dir': 'templates',
                'upload_dir': 'uploads'
            },
            'analysis': {
                'word_cloud': {
                    'max_words': 100,
                    'width': 800,
                    'height': 400
                },
                'summary': {
                    'max_sentences': 3,
                    'max_length': 200
                }
            },
            'security': {
                'rate_limit': {
                    'max_requests': 100,
                    'window_seconds': 60
                },
                'allowed_hosts': ['localhost', '127.0.0.1']
            },
            'outputs': {
                'summary_dir': 'conversation_summaries',
                'analysis_dir': 'analysis_output'
            }
        }
        
        # Set defaults for missing values
        for category, settings in defaults.items():
            if category not in self._config:
                self._config[category] = {}
            
            if isinstance(settings, dict):
                for key, value in settings.items():
                    if isinstance(value, dict):
                        if key not in self._config[category]:
                            self._config[category][key] = {}
                        
                        for subkey, subvalue in value.items():
                            if subkey not in self._config[category][key]:
                                self._config[category][key][subkey] = subvalue
                    elif key not in self._config[category]:
                        self._config[category][key] = value
            elif category not in self._config:
                self._config[category] = settings

def get_config() -> Configuration:
    """
    Get the global configuration instance.
    
    Returns:
        Configuration instance
    """
    global _config_instance
    
    if _config_instance is None:
        _config_instance = Configuration()
    
    return _config_instance

# Global configuration instance
_config_instance: Optional[Configuration] = None
