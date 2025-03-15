# Configuration Utilities

This component provides centralized configuration management for the ChatGPT Data Processor, supporting different environments and validation methods.

## Key Features

- Environment-specific configuration (development, testing, production)
- Configuration loading from JSON files or environment variables
- Robust validation with type checking and constraints
- Secure handling of sensitive configuration values
- Default values for optional configuration parameters

## Implementation

```python
#!/usr/bin/env python3
"""
Configuration Utilities for ChatGPT Data Processor

This module provides centralized configuration management with support for
different environments and configuration validation methods.
"""

import os
import json
import re
import logging
from typing import Dict, Any, Optional, List, Union, Tuple, Set

class ConfigValidator:
    """Validates configuration values against expected types and constraints."""
    
    @staticmethod
    def validate_string(value: Any, min_length: int = None, max_length: int = None, pattern: str = None) -> bool:
        """
        Validate a string.
        
        Args:
            value: Value to validate
            min_length: Minimum length (optional)
            max_length: Maximum length (optional)
            pattern: Regex pattern to match (optional)
            
        Returns:
            True if valid, False otherwise
        """
        if not isinstance(value, str):
            return False
        
        if min_length is not None and len(value) < min_length:
            return False
        
        if max_length is not None and len(value) > max_length:
            return False
        
        if pattern is not None and not re.match(pattern, value):
            return False
        
        return True
    
    @staticmethod
    def validate_integer(value: Any, min_value: int = None, max_value: int = None) -> bool:
        """
        Validate an integer.
        
        Args:
            value: Value to validate
            min_value: Minimum value (optional)
            max_value: Maximum value (optional)
            
        Returns:
            True if valid, False otherwise
        """
        try:
            int_value = int(value)
        except (ValueError, TypeError):
            return False
        
        if min_value is not None and int_value < min_value:
            return False
        
        if max_value is not None and int_value > max_value:
            return False
        
        return True
    
    @staticmethod
    def validate_float(value: Any, min_value: float = None, max_value: float = None) -> bool:
        """
        Validate a float.
        
        Args:
            value: Value to validate
            min_value: Minimum value (optional)
            max_value: Maximum value (optional)
            
        Returns:
            True if valid, False otherwise
        """
        try:
            float_value = float(value)
        except (ValueError, TypeError):
            return False
        
        if min_value is not None and float_value < min_value:
            return False
        
        if max_value is not None and float_value > max_value:
            return False
        
        return True
    
    @staticmethod
    def validate_boolean(value: Any) -> bool:
        """
        Validate a boolean.
        
        Args:
            value: Value to validate
            
        Returns:
            True if valid, False otherwise
        """
        if isinstance(value, bool):
            return True
        
        if isinstance(value, str):
            lower_value = value.lower()
            return lower_value in ('true', 'false', '1', '0', 'yes', 'no')
        
        if isinstance(value, int):
            return value in (0, 1)
        
        return False
    
    @staticmethod
    def validate_list(value: Any, item_type: str = None, min_length: int = None, max_length: int = None) -> bool:
        """
        Validate a list.
        
        Args:
            value: Value to validate
            item_type: Type of items ('string', 'integer', 'float', 'boolean')
            min_length: Minimum length (optional)
            max_length: Maximum length (optional)
            
        Returns:
            True if valid, False otherwise
        """
        if not isinstance(value, list):
            return False
        
        if min_length is not None and len(value) < min_length:
            return False
        
        if max_length is not None and len(value) > max_length:
            return False
        
        if item_type:
            validator_method = getattr(ConfigValidator, f"validate_{item_type}", None)
            if validator_method:
                for item in value:
                    if not validator_method(item):
                        return False
        
        return True
    
    @staticmethod
    def validate_dict(value: Any, required_keys: List[str] = None) -> bool:
        """
        Validate a dictionary.
        
        Args:
            value: Value to validate
            required_keys: List of required keys (optional)
            
        Returns:
            True if valid, False otherwise
        """
        if not isinstance(value, dict):
            return False
        
        if required_keys:
            for key in required_keys:
                if key not in value:
                    return False
        
        return True

class ConfigManager:
    """Manages application configuration with environment support."""
    
    def __init__(self, config_dir: str = None, env: str = None, log_level=logging.INFO):
        """
        Initialize the configuration manager.
        
        Args:
            config_dir: Directory containing configuration files
            env: Environment name (development, testing, production)
            log_level: Logging level
        """
        self.config_dir = config_dir or os.path.join(os.path.dirname(__file__), 'config')
        self.env = env or os.environ.get('APP_ENV', 'development')
        self.config = {}
        self.logger = logging.getLogger("config_manager")
        self.logger.setLevel(log_level)
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        
        # Create config directory if it doesn't exist
        os.makedirs(self.config_dir, exist_ok=True)
    
    def load_config(self) -> Dict[str, Any]:
        """
        Load configuration from files and environment variables.
        
        Returns:
            Configuration dictionary
        """
        # Load base config
        base_config_path = os.path.join(self.config_dir, 'config.json')
        if os.path.exists(base_config_path):
            self.config = self._load_config_file(base_config_path)
        
        # Load environment-specific config
        env_config_path = os.path.join(self.config_dir, f'config.{self.env}.json')
        if os.path.exists(env_config_path):
            env_config = self._load_config_file(env_config_path)
            self._deep_update(self.config, env_config)
        
        # Override with environment variables
        self._load_from_env()
        
        self.logger.info(f"Configuration loaded for environment: {self.env}")
        return self.config
    
    def _load_config_file(self, file_path: str) -> Dict[str, Any]:
        """
        Load configuration from a JSON file.
        
        Args:
            file_path: Path to the configuration file
            
        Returns:
            Configuration dictionary
        """
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Error loading config file {file_path}: {e}")
            return {}
    
    def _deep_update(self, target: Dict[str, Any], source: Dict[str, Any]) -> None:
        """
        Deep update a nested dictionary.
        
        Args:
            target: Target dictionary to update
            source: Source dictionary with updates
        """
        for key, value in source.items():
            if isinstance(value, dict) and key in target and isinstance(target[key], dict):
                self._deep_update(target[key], value)
            else:
                target[key] = value
    
    def _load_from_env(self) -> None:
        """Load configuration from environment variables."""
        prefix = 'APP_'
        
        for key, value in os.environ.items():
            if key.startswith(prefix):
                # Convert APP_DATABASE_URL to database.url
                config_key = key[len(prefix):].lower().replace('_', '.')
                self._set_nested_key(self.config, config_key, value)
    
    def _set_nested_key(self, config: Dict[str, Any], key: str, value: Any) -> None:
        """
        Set a nested key in the configuration.
        
        Args:
            config: Configuration dictionary
            key: Dot-separated key path
            value: Value to set
        """
        parts = key.split('.')
        current = config
        
        # Navigate to the final container
        for part in parts[:-1]:
            if part not in current:
                current[part] = {}
            elif not isinstance(current[part], dict):
                current[part] = {}
            current = current[part]
        
        # Set the value
        current[parts[-1]] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value.
        
        Args:
            key: Dot-separated key path
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        parts = key.split('.')
        current = self.config
        
        for part in parts:
            if part not in current:
                return default
            current = current[part]
        
        return current
    
    def validate_config(self, schema: Dict[str, Dict[str, Any]]) -> Tuple[bool, Dict[str, str]]:
        """
        Validate configuration against a schema.
        
        Args:
            schema: Validation schema
            
        Returns:
            (is_valid, errors) tuple
        """
        is_valid = True
        errors = {}
        
        for field, rules in schema.items():
            value = self.get(field)
            
            # Check if required
            required = rules.get('required', False)
            if required and (value is None or value == ""):
                errors[field] = "This field is required."
                is_valid = False
                continue
            
            # Skip validation if field is not present and not required
            if value is None:
                continue
            
            # Validate by type
            field_type = rules.get('type', 'string')
            validator_method = getattr(ConfigValidator, f"validate_{field_type}", None)
            
            if validator_method:
                # Extract validation parameters
                validation_params = {k: v for k, v in rules.items() 
                                    if k not in ('type', 'required')}
                
                if not validator_method(value, **validation_params):
                    errors[field] = f"Invalid {field_type} value."
                    is_valid = False
        
        return is_valid, errors
    
    def save_config(self, env: str = None) -> bool:
        """
        Save the current configuration to a file.
        
        Args:
            env: Environment to save for, or None for current
            
        Returns:
            True if successful, False otherwise
        """
        save_env = env or self.env
        config_path = os.path.join(self.config_dir, f'config.{save_env}.json')
        
        try:
            with open(config_path, 'w') as f:
                json.dump(self.config, f, indent=2)
            
            self.logger.info(f"Configuration saved to {config_path}")
            return True
        except Exception as e:
            self.logger.error(f"Error saving configuration: {e}")
            return False
```

## Usage Example

```python
# Import the configuration manager
from config_utils import ConfigManager

# Create a configuration manager
config_manager = ConfigManager(config_dir='./config', env='development')

# Load configuration
config = config_manager.load_config()

# Access configuration values
db_path = config_manager.get('database.path', 'default.db')
log_level = config_manager.get('logging.level', 'INFO')

# Validate configuration
schema = {
    'database.path': {
        'type': 'string',
        'required': True,
        'min_length': 1
    },
    'logging.level': {
        'type': 'string',
        'required': False,
        'pattern': r'^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$'
    }
}

is_valid, errors = config_manager.validate_config(schema)
if not is_valid:
    print(f"Configuration errors: {errors}")
```

## Integration Points

- **Database Utilities**: Provides database connection parameters
- **Pattern Detector**: Configures pattern detection thresholds and behavior
- **NLP Pipeline**: Sets up NLP components and analysis parameters
- **Main Application**: Centralizes configuration for the entire application
