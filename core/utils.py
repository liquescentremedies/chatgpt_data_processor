"""
Unified utilities module for ChatGPT Data Processor.
Consolidates database, logging, and configuration utilities.
"""

import logging
import sqlite3
import configparser
import os
from typing import Optional, Any, Dict
from pathlib import Path

# Configure logging
def setup_logging(log_level: int = logging.INFO) -> logging.Logger:
    """
    Set up logging configuration.

    Args:
        log_level: Logging level (default: INFO)

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger("chatgpt_processor")
    logger.setLevel(log_level)

    if not logger.handlers:
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)

        # Create file handler
        file_handler = logging.FileHandler("chatgpt_processor.log")
        file_handler.setLevel(log_level)

        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

        # Add formatter to handlers
        console_handler.setFormatter(formatter)
        file_handler.setFormatter(formatter)

        # Add handlers to logger
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

    return logger

# Database utilities
class DatabaseManager:
    """Manages database connections and operations."""

    def __init__(self, db_path: str):
        """
        Initialize database manager.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.logger = setup_logging()

    def get_connection(self) -> sqlite3.Connection:
        """
        Get a database connection.

        Returns:
            SQLite connection object
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Enable row factory for named columns
            return conn
        except Exception as e:
            self.logger.error(f"Failed to connect to database: {e}")
            raise

    def execute_query(self, query: str, params: tuple = ()) -> Optional[list]:
        """
        Execute a SQL query and return results.

        Args:
            query: SQL query string
            params: Query parameters

        Returns:
            Query results as list of rows, or None if error
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                if query.strip().upper().startswith("SELECT"):
                    return cursor.fetchall()
                conn.commit()
                return None
        except Exception as e:
            self.logger.error(f"Query execution failed: {e}")
            return None

    def execute_script(self, script: str) -> bool:
        """
        Execute a SQL script.

        Args:
            script: SQL script string

        Returns:
            True if successful, False otherwise
        """
        try:
            with self.get_connection() as conn:
                conn.executescript(script)
                return True
        except Exception as e:
            self.logger.error(f"Script execution failed: {e}")
            return False

# Configuration utilities
class ConfigManager:
    """Manages application configuration."""

    def __init__(self, config_path: str = "config.ini"):
        """
        Initialize configuration manager.

        Args:
            config_path: Path to configuration file
        """
        self.config_path = config_path
        self.config = configparser.ConfigParser()
        self.logger = setup_logging()

        # Load or create default configuration
        if os.path.exists(config_path):
            self.load_config()
        else:
            self.create_default_config()

    def create_default_config(self):
        """Create default configuration file."""
        self.config["Database"] = {
            "path": "chatgpt_data.db",
            "backup_path": "backups/"
        }

        self.config["Logging"] = {
            "level": "INFO",
            "file": "chatgpt_processor.log"
        }

        self.config["Analysis"] = {
            "embedding_model": "all-MiniLM-L6-v2",
            "min_similarity_score": "0.8",
            "max_tokens": "512"
        }

        self.save_config()

    def load_config(self):
        """Load configuration from file."""
        try:
            self.config.read(self.config_path)
        except Exception as e:
            self.logger.error(f"Failed to load configuration: {e}")
            self.create_default_config()

    def save_config(self):
        """Save current configuration to file."""
        try:
            with open(self.config_path, 'w') as config_file:
                self.config.write(config_file)
        except Exception as e:
            self.logger.error(f"Failed to save configuration: {e}")

    def get_value(self, section: str, key: str, default: Any = None) -> Any:
        """
        Get configuration value.

        Args:
            section: Configuration section
            key: Configuration key
            default: Default value if not found

        Returns:
            Configuration value or default
        """
        try:
            return self.config[section][key]
        except:
            return default

    def set_value(self, section: str, key: str, value: str):
        """
        Set configuration value.

        Args:
            section: Configuration section
            key: Configuration key
            value: Value to set
        """
        if section not in self.config:
            self.config[section] = {}
        self.config[section][key] = str(value)
        self.save_config()

# Path utilities
def ensure_path_exists(path: str):
    """
    Ensure a directory path exists, creating it if necessary.

    Args:
        path: Directory path to ensure
    """
    Path(path).mkdir(parents=True, exist_ok=True)

def get_project_root() -> Path:
    """
    Get the project root directory.

    Returns:
        Path object for project root
    """
    return Path(__file__).parent.parent

# File utilities
def safe_file_write(path: str, content: str, mode: str = 'w'):
    """
    Safely write content to a file, ensuring the directory exists.

    Args:
        path: File path
        content: Content to write
        mode: File open mode (default: 'w')
    """
    try:
        directory = os.path.dirname(path)
        if directory:
            ensure_path_exists(directory)
        with open(path, mode, encoding='utf-8') as f:
            f.write(content)
    except Exception as e:
        logger = setup_logging()
        logger.error(f"Failed to write file {path}: {e}")
        raise

def safe_file_read(path: str, default: Any = None) -> Optional[str]:
    """
    Safely read content from a file.

    Args:
        path: File path
        default: Default value if file cannot be read

    Returns:
        File content or default value
    """
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        logger = setup_logging()
        logger.error(f"Failed to read file {path}: {e}")
        return default
