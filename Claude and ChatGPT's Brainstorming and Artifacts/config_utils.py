#!/usr/bin/env python3
"""
Configuration Utilities for ChatGPT Data Processor

This module provides centralized configuration management with support
for different environments and configuration validation.
"""

import os
import json
import logging
import copy
import re
from typing import Any, Dict, List, Optional, Union, TypeVar, Generic, Set, Callable

# Try to import from utilities
try:
    from logging_utils import get_logger
    logger = get_logger("chatgpt_config")
except ImportError:
    # Fallback to standard configuration
    logger = logging.getLogger("chatgpt_config")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)

# Type for configuration values
T = TypeVar('T')

class ConfigurationError(Exception):
    """Exception raised for configuration errors."""
    pass

class ConfigValidator:
    """Configuration validator."""
    
    @staticmethod
    def validate_string(value: Any, min_length: int = None, max_length: int = None, pattern: str = None) -> bool:
        """
        Validate a string.
        
        Args:
            value: Value to validate
            min_length: Minimum length (optional)
            max_length: Maximum length (optional)
            pattern: Regex pattern (optional)
            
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
    def validate_number(value: Any, min_value: float = None, max_value: float = None, is_integer: bool = False) -> bool:
        """
        Validate a number.
        
        Args:
            value: Value to validate
            min_value: Minimum value (optional)
            max_value: Maximum value (optional)
            is_integer: Whether the value must be an integer
            
        Returns:
            True if valid, False otherwise
        """
        if is_integer and not isinstance(value, int):
            try:
                value = int(value)
            except (ValueError, TypeError):
                return False
        elif not isinstance(value, (int, float)):
            try:
                value = float(value)
            except (ValueError, TypeError):
                return False
        
        if min_value is not None and value < min_value:
            return False
        
        if max_value is not None and value > max_value:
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
            return value.lower() in ('true', 'false', '1', '0', 'yes', 'no', 'y', 'n')
        
        if isinstance(value, int):
            return value in (0, 1)
        
        return False
    
    @staticmethod
    def validate_list(value: Any, item_validator: Callable[[Any], bool] = None, min_length: int = None, max_length: int = None) -> bool:
        """
        Validate a list.
        
        Args:
            value: Value to validate
            item_validator: Function to validate each item (optional)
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
        
        if item_validator:
            return all(item_validator(item) for item in value)
        
        return True
    
    @staticmethod
    def validate_dict(value: Any, schema: Dict[str, Dict[str, Any]] = None) -> bool:
        """
        Validate a dictionary.
        
        Args:
            value: Value to validate
            schema: Validation schema (optional)
            
        Returns:
            True if valid, False otherwise
        """
        if not isinstance(value, dict):
            return False
        
        if schema:
            for key, rules in schema.items():
                if key not in value and rules.get('required', False):
                    return False
                
                if key in value:
                    value_to_validate = value[key]
                    
                    # Check type
                    value_type = rules.get('type')
                    if value_type == 'string':
                        if not ConfigValidator.validate_string(
                            value_to_validate,
                            min_length=rules.get('min_length'),
                            max_length=rules.get('max_length'),
                            pattern=rules.get('pattern')
                        ):
                            return False
                    elif value_type in ('number', 'integer'):
                        if not ConfigValidator.validate_number(
                            value_to_validate,
                            min_value=rules.get('min_value'),
                            max_value=rules.get('max_value'),
                            is_integer=(value_type == 'integer')
                        ):
                            return False
                    elif value_type == 'boolean':
                        if not ConfigValidator.validate_boolean(value_to_validate):
                            return False
                    elif value_type == 'array' or value_type == 'list':
                        item_schema = rules.get('items')
                        item_validator = None
                        
                        if item_schema:
                            item_type = item_schema.get('type')
                            if item_type == 'string':
                                item_validator = lambda x: ConfigValidator.validate_string(
                                    x,
                                    min_length=item_schema.get('min_length'),
                                    max_length=item_schema.get('max_length'),
                                    pattern=item_schema.get('pattern')
                                )
                            elif item_type in ('number', 'integer'):
                                item_validator = lambda x: ConfigValidator.validate_number(
                                    x,
                                    min_value=item_schema.get('min_value'),
                                    max_value=item_schema.get('max_value'),
                                    is_integer=(item_type == 'integer')
                                )
                            elif item_type == 'boolean':
                                item_validator = ConfigValidator.validate_boolean
                        
                        if not ConfigValidator.validate_list(
                            value_to_validate,
                            item_validator=item_validator,
                            min_length=rules.get('min_length'),
                            max_length=rules.get('max_length')
                        ):
                            return False
                    elif value_type == 'object' or value_type == 'dict':
                        if not ConfigValidator.validate_dict(
                            value_to_validate,
                            schema=rules.get('properties')
                        ):
                            return False
        
        return True
    
    @staticmethod
    def validate_enum(value: Any, allowed_values: List[Any]) -> bool:
        """
        Validate that a value is in a list of allowed values.
        
        Args:
            value: Value to validate
            allowed_values: List of allowed values
            
        Returns:
            True if valid, False otherwise
        """
        return value in allowed_values

class Configuration:
    """Configuration manager for ChatGPT Data Processor."""
    
    def __init__(self, config_file: Optional[str] = None, env: str = None):
        """
        Initialize configuration.
        
        Args:
            config_file: Path to configuration file (default: config.json or env-specific)
            env: Environment name (e.g., 'development', 'production')
        """
        self._config: Dict[str, Any] = {}
        self._env = env or os.environ.get('CHATGPT_ENV', 'development')
        
        # Choose config file based on environment
        if config_file is None:
            env_config = f"config.{self._env}.json"
            if os.path.exists(env_config):
                self._config_file = env_config
            else:
                self._config_file = 'config.json'
        else:
            self._config_file = config_file
        
        # Validation schemas for different sections
        self._validation_schemas: Dict[str, Dict[str, Dict[str, Any]]] = {}
        
        # Load configuration
        self.load_config()
        
        # Set sensible defaults
        self._set_defaults()
        
        # Register built-in validation schemas
        self._register_built_in_schemas()
    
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
    
    def validate(self) -> Tuple[bool, Dict[str, List[str]]]:
        """
        Validate the entire configuration.
        
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors: Dict[str, List[str]] = {}
        
        for section, schema in self._validation_schemas.items():
            section_config = self.get(section, {})
            
            # Validate each section
            is_valid, section_errors = self.validate_section(section, section_config)
            
            if not is_valid:
                errors[section] = section_errors
        
        return len(errors) == 0, errors
    
    def validate_section(self, section: str, config: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate a configuration section.
        
        Args:
            section: Section name
            config: Section configuration
            
        Returns:
            Tuple of (is_valid, error_messages)
        """
        if section not in self._validation_schemas:
            return True, []
        
        schema = self._validation_schemas[section]
        errors: List[str] = []
        
        for key, rules in schema.items():
            # Check required fields
            if rules.get('required', False) and (key not in config or config[key] is None):
                errors.append(f"Missing required field: {key}")
                continue
            
            # Skip validation if field is not present and not required
            if key not in config:
                continue
            
            value = config[key]
            field_type = rules.get('type')
            
            # Validate based on type
            if field_type == 'string':
                if not ConfigValidator.validate_string(
                    value,
                    min_length=rules.get('min_length'),
                    max_length=rules.get('max_length'),
                    pattern=rules.get('pattern')
                ):
                    errors.append(f"Invalid string value for {key}")
            
            elif field_type in ('number', 'integer'):
                if not ConfigValidator.validate_number(
                    value,
                    min_value=rules.get('min_value'),
                    max_value=rules.get('max_value'),
                    is_integer=(field_type == 'integer')
                ):
                    errors.append(f"Invalid {'integer' if field_type == 'integer' else 'number'} value for {key}")
            
            elif field_type == 'boolean':
                if not ConfigValidator.validate_boolean(value):
                    errors.append(f"Invalid boolean value for {key}")
            
            elif field_type in ('array', 'list'):
                item_schema = rules.get('items')
                item_validator = None
                
                if item_schema:
                    item_type = item_schema.get('type')
                    if item_type == 'string':
                        item_validator = lambda x: ConfigValidator.validate_string(
                            x,
                            min_length=item_schema.get('min_length'),
                            max_length=item_schema.get('max_length'),
                            pattern=item_schema.get('pattern')
                        )
                    elif item_type in ('number', 'integer'):
                        item_validator = lambda x: ConfigValidator.validate_number(
                            x,
                            min_value=item_schema.get('min_value'),
                            max_value=item_schema.get('max_value'),
                            is_integer=(item_type == 'integer')
                        )
                    elif item_type == 'boolean':
                        item_validator = ConfigValidator.validate_boolean
                
                if not ConfigValidator.validate_list(
                    value,
                    item_validator=item_validator,
                    min_length=rules.get('min_length'),
                    max_length=rules.get('max_length')
                ):
                    errors.append(f"Invalid list value for {key}")
            
            elif field_type in ('object', 'dict'):
                if not ConfigValidator.validate_dict(
                    value,
                    schema=rules.get('properties')
                ):
                    errors.append(f"Invalid object value for {key}")
            
            # Validate enum values
            enum_values = rules.get('enum')
            if enum_values and not ConfigValidator.validate_enum(value, enum_values):
                errors.append(f"Value for {key} must be one of: {', '.join(str(v) for v in enum_values)}")
        
        return len(errors) == 0, errors
    
    def register_validation_schema(self, section: str, schema: Dict[str, Dict[str, Any]]) -> None:
        """
        Register a validation schema for a configuration section.
        
        Args:
            section: Section name
            schema: Validation schema
        """
        self._validation_schemas[section] = schema
    
    def _register_built_in_schemas(self) -> None:
        """Register built-in validation schemas."""
        # Database schema
        self.register_validation_schema('database', {
            'files_db': {
                'type': 'string',
                'required': True,
                'min_length': 1
            },
            'dialogue_db': {
                'type': 'string',
                'required': True,
                'min_length': 1
            },
            'search_index_db': {
                'type': 'string',
                'required': True,
                'min_length': 1
            },
            'summary_db': {
                'type': 'string',
                'required': True,
                'min_length': 1
            },
            'enhanced_db': {
                'type': 'string',
                'required': True,
                'min_length': 1
            },
            'backup_dir': {
                'type': 'string',
                'required': True,
                'min_length': 1
            }
        })
        
        # Logging schema
        self.register_validation_schema('logging', {
            'level': {
                'type': 'string',
                'required': True,
                'enum': ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
            },
            'log_dir': {
                'type': 'string',
                'required': True,
                'min_length': 1
            },
            'console': {
                'type': 'boolean',
                'required': True
            },
            'file': {
                'type': 'boolean',
                'required': True
            }
        })
        
        # Web schema
        self.register_validation_schema('web', {
            'host': {
                'type': 'string',
                'required': True,
                'min_length': 1
            },
            'port': {
                'type': 'integer',
                'required': True,
                'min_value': 1,
                'max_value': 65535
            },
            'debug': {
                'type': 'boolean',
                'required': True
            },
            'static_dir': {
                'type': 'string',
                'required': True,
                'min_length': 1
            },
            'templates_dir': {
                'type': 'string',
                'required': True,
                'min_length': 1
            },
            'upload_dir': {
                'type': 'string',
                'required': True,
                'min_length': 1
            }
        })
        
        # Analysis schema
        self.register_validation_schema('analysis', {
            'word_cloud': {
                'type': 'object',
                'required': True,
                'properties': {
                    'max_words': {
                        'type': 'integer',
                        'required': True,
                        'min_value': 1
                    },
                    'width': {
                        'type': 'integer',
                        'required': True,
                        'min_value': 100
                    },
                    'height': {
                        'type': 'integer',
                        'required': True,
                        'min_value': 100
                    }
                }
            },
            'summary': {
                'type': 'object',
                'required': True,
                'properties': {
                    'max_sentences': {
                        'type': 'integer',
                        'required': True,
                        'min_value': 1
                    },
                    'max_length': {
                        'type': 'integer',
                        'required': True,
                        'min_value': 1
                    }
                }
            }
        })
        
        # Security schema
        self.register_validation_schema('security', {
            'rate_limit': {
                'type': 'object',
                'required': True,
                'properties': {
                    'max_requests': {
                        'type': 'integer',
                        'required': True,
                        'min_value': 1
                    },
                    'window_seconds': {
                        'type': 'integer',
                        'required': True,
                        'min_value': 1
                    }
                }
            },
            'allowed_hosts': {
                'type': 'array',
                'required': True,
                'min_length': 1,
                'items': {
                    'type': 'string',
                    'min_length': 1
                }
            }
        })
        
        # Outputs schema
        self.register_validation_schema('outputs', {
            'summary_dir': {
                'type': 'string',
                'required': True,
                'min_length': 1
            },
            'analysis_dir': {
                'type': 'string',
                'required': True,
                'min_length': 1
            }
        })
    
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
    
    def get_all(self) -> Dict[str, Any]:
        """
        Get the entire configuration.
        
        Returns:
            Configuration dictionary (copy)
        """
        return copy.deepcopy(self._config)
    
    def set_all(self, config: Dict[str, Any]) -> None:
        """
        Set the entire configuration.
        
        Args:
            config: Configuration dictionary
        """
        self._config = copy.deepcopy(config)
    
    def merge(self, config: Dict[str, Any]) -> None:
        """
        Merge configuration with existing configuration.
        
        Args:
            config: Configuration to merge
        """
        self._merge_dict(self._config, config)
    
    def _merge_dict(self, target: Dict[str, Any], source: Dict[str, Any]) -> None:
        """
        Merge source dictionary into target dictionary.
        
        Args:
            target: Target dictionary
            source: Source dictionary
        """
        for key, value in source.items():
            if key in target and isinstance(target[key], dict) and isinstance(value, dict):
                self._merge_dict(target[key], value)
            else:
                target[key] = copy.deepcopy(value)
    
    def to_env_vars(self, prefix: str = 'CHATGPT_') -> Dict[str, str]:
        """
        Convert configuration to environment variables.
        
        Args:
            prefix: Environment variable prefix
            
        Returns:
            Dictionary of environment variables
        """
        env_vars = {}
        
        def _process_dict(d, path=""):
            for key, value in d.items():
                new_path = f"{path}_{key}" if path else key
                
                if isinstance(value, dict):
                    _process_dict(value, new_path)
                else:
                    env_key = f"{prefix}{new_path.upper()}"
                    env_value = str(value)
                    env_vars[env_key] = env_value
        
        _process_dict(self._config)
        
        return env_vars
    
    def from_env_vars(self, prefix: str = 'CHATGPT_') -> None:
        """
        Load configuration from environment variables.
        
        Args:
            prefix: Environment variable prefix
        """
        # Get all environment variables with the prefix
        env_vars = {k: v for k, v in os.environ.items() if k.startswith(prefix)}
        
        for env_key, env_value in env_vars.items():
            # Remove prefix
            key = env_key[len(prefix):]
            
            # Convert to lowercase
            key = key.lower()
            
            # Split into path
            parts = key.split('_')
            
            # Navigate to the correct location in config
            config = self._config
            for part in parts[:-1]:
                if part not in config:
                    config[part] = {}
                elif not isinstance(config[part], dict):
                    config[part] = {}
                
                config = config[part]
            
            # Set the value (convert to appropriate type)
            if env_value.lower() in ('true', 'false'):
                config[parts[-1]] = env_value.lower() == 'true'
            elif env_value.isdigit():
                config[parts[-1]] = int(env_value)
            elif env_value.replace('.', '', 1).isdigit() and env_value.count('.') == 1:
                config[parts[-1]] = float(env_value)
            else:
                config[parts[-1]] = env_value
    
    def get_env(self) -> str:
        """
        Get the current environment.
        
        Returns:
            Environment name
        """
        return self._env


# Global configuration instance
_config_instance: Optional[Configuration] = None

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

def load_config(config_file: str = None, env: str = None) -> Configuration:
    """
    Load configuration from file.
    
    Args:
        config_file: Path to configuration file
        env: Environment name
        
    Returns:
        Configuration instance
    """
    global _config_instance
    
    _config_instance = Configuration(config_file, env)
    return _config_instance

def save_config() -> bool:
    """
    Save configuration to file.
    
    Returns:
        True if successful, False otherwise
    """
    config = get_config()
    return config.save_config()

def validate_config() -> Tuple[bool, Dict[str, List[str]]]:
    """
    Validate configuration.
    
    Returns:
        Tuple of (is_valid, error_messages)
    """
    config = get_config()
    return config.validate()

def generate_default_config(output_file: str = 'config.json') -> bool:
    """
    Generate a default configuration file.
    
    Args:
        output_file: Output file path
        
    Returns:
        True if successful, False otherwise
    """
    config = Configuration()
    config._config_file = output_file
    return config.save_config()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Configuration Utility")
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # Generate command
    generate_parser = subparsers.add_parser("generate", help="Generate default configuration")
    generate_parser.add_argument("--output", default="config.json", help="Output file path")
    
    # Validate command
    validate_parser = subparsers.add_parser("validate", help="Validate configuration")
    validate_parser.add_argument("--config", help="Configuration file path")
    
    # Get command
    get_parser = subparsers.add_parser("get", help="Get configuration value")
    get_parser.add_argument("key", help="Configuration key (dot notation)")
    get_parser.add_argument("--config", help="Configuration file path")
    
    # Set command
    set_parser = subparsers.add_parser("set", help="Set configuration value")
    set_parser.add_argument("key", help="Configuration key (dot notation)")
    set_parser.add_argument("value", help="Configuration value")
    set_parser.add_argument("--config", help="Configuration file path")
    
    args = parser.parse_args()
    
    if args.command == "generate":
        if generate_default_config(args.output):
            print(f"Generated default configuration at {args.output}")
        else:
            print("Failed to generate default configuration")
    
    elif args.command == "validate":
        if args.config:
            config = load_config(args.config)
        else:
            config = get_config()
        
        is_valid, errors = config.validate()
        
        if is_valid:
            print("Configuration is valid!")
        else:
            print("Configuration is invalid:")
            for section, section_errors in errors.items():
                print(f"  Section '{section}':")
                for error in section_errors:
                    print(f"    - {error}")
    
    elif args.command == "get":
        if args.config:
            config = load_config(args.config)
        else:
            config = get_config()
        
        value = config.get(args.key)
        print(json.dumps(value, indent=2))
    
    elif args.command == "set":
        if args.config:
            config = load_config(args.config)
        else:
            config = get_config()
        
        # Convert value to appropriate type
        value = args.value
        if value.lower() in ('true', 'false'):
            value = value.lower() == 'true'
        elif value.isdigit():
            value = int(value)
        elif value.replace('.', '', 1).isdigit() and value.count('.') == 1:
            value = float(value)
        
        config.set(args.key, value)
        
        if config.save_config():
            print(f"Set {args.key} = {value}")
        else:
            print(f"Failed to save configuration")
    
    else:
        parser.print_help()
