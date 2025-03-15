# ChatGPT Data Processor Project Improvements
# ============================================

"""
This file contains all the improvement modules developed for the ChatGPT Data Processor project.
Copy and paste each section into its own file in your project directory.
"""

# ============================================
# database_utils.py
# ============================================

#!/usr/bin/env python3
"""
Database Utilities for ChatGPT Data Processor

This module provides centralized database access functions, standardized error handling,
and connection pooling for the ChatGPT Data Processor project.
"""

import sqlite3
import logging
import os
import threading
from typing import Dict, Any, Optional, List, Tuple, Union, Callable

# Configure logging
logger = logging.getLogger("chatgpt_db")

# Connection pool - dictionary to store connections per thread
_connection_pools: Dict[str, Dict[int, sqlite3.Connection]] = {}
_connection_locks: Dict[str, threading.Lock] = {}

def init_logging(log_level=logging.INFO):
    """
    Initialize centralized logging configuration.
    
    Args:
        log_level: Logging level (default: INFO)
    """
    global logger
    logger.setLevel(log_level)
    
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        # Add file handler
        file_handler = logging.FileHandler("chatgpt_db.log")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    # Set as default logger for sqlite3
    sqlite3.enable_callback_tracebacks(True)

def get_db_connection(db_path: str, row_factory: bool = True) -> sqlite3.Connection:
    """
    Get a database connection from the connection pool.
    
    Args:
        db_path: Path to the SQLite database file
        row_factory: Whether to use sqlite3.Row as row_factory
        
    Returns:
        SQLite database connection
    
    Raises:
        sqlite3.Error: If there's an error connecting to the database
    """
    # Verify the database exists
    if not os.path.exists(db_path):
        logger.error(f"Database not found: {db_path}")
        raise FileNotFoundError(f"Database not found: {db_path}")
    
    # Get thread ID for thread-local connections
    thread_id = threading.get_ident()
    
    # Initialize connection pool for this database if it doesn't exist
    if db_path not in _connection_pools:
        _connection_pools[db_path] = {}
        _connection_locks[db_path] = threading.Lock()
    
    # Get or create connection for this thread
    with _connection_locks[db_path]:
        if thread_id not in _connection_pools[db_path]:
            try:
                conn = sqlite3.connect(db_path)
                if row_factory:
                    conn.row_factory = sqlite3.Row
                
                # Enable foreign keys
                conn.execute("PRAGMA foreign_keys = ON")
                
                _connection_pools[db_path][thread_id] = conn
                logger.debug(f"Created new connection to {db_path} for thread {thread_id}")
            except sqlite3.Error as e:
                logger.error(f"Error connecting to database {db_path}: {e}")
                raise
    
    return _connection_pools[db_path][thread_id]

def close_db_connections():
    """Close all database connections in the connection pool."""
    for db_path, connections in _connection_pools.items():
        with _connection_locks[db_path]:
            for thread_id, conn in list(connections.items()):
                try:
                    conn.close()
                    del connections[thread_id]
                    logger.debug(f"Closed connection to {db_path} for thread {thread_id}")
                except sqlite3.Error as e:
                    logger.warning(f"Error closing connection to {db_path}: {e}")

def execute_query(
    db_path: str, 
    query: str, 
    parameters: tuple = (),
    fetch_one: bool = False,
    commit: bool = False
) -> Union[List[sqlite3.Row], sqlite3.Row, None]:
    """
    Execute a SQL query with proper error handling.
    
    Args:
        db_path: Path to the SQLite database file
        query: SQL query to execute
        parameters: Query parameters
        fetch_one: Whether to fetch one result or all results
        commit: Whether to commit the transaction
        
    Returns:
        Query results or None if no results
        
    Raises:
        sqlite3.Error: If there's an error executing the query
    """
    conn = None
    try:
        conn = get_db_connection(db_path)
        cursor = conn.execute(query, parameters)
        
        if fetch_one:
            result = cursor.fetchone()
        else:
            result = cursor.fetchall()
        
        if commit:
            conn.commit()
            
        return result
    except sqlite3.Error as e:
        logger.error(f"Error executing query on {db_path}: {e}")
        logger.error(f"Query: {query}")
        logger.error(f"Parameters: {parameters}")
        if conn and commit:
            conn.rollback()
        raise
    except Exception as e:
        logger.error(f"Unexpected error executing query on {db_path}: {e}")
        if conn and commit:
            conn.rollback()
        raise

def execute_transaction(db_path: str, operations: List[Tuple[str, tuple]]) -> bool:
    """
    Execute multiple operations in a single transaction.
    
    Args:
        db_path: Path to the SQLite database file
        operations: List of (query, parameters) tuples
        
    Returns:
        True if successful, False otherwise
    """
    conn = None
    try:
        conn = get_db_connection(db_path)
        conn.execute("BEGIN TRANSACTION")
        
        for query, parameters in operations:
            conn.execute(query, parameters)
        
        conn.commit()
        return True
    except sqlite3.Error as e:
        logger.error(f"Transaction error on {db_path}: {e}")
        if conn:
            conn.rollback()
        return False
    except Exception as e:
        logger.error(f"Unexpected transaction error on {db_path}: {e}")
        if conn:
            conn.rollback()
        return False

def backup_database(source_db_path: str, backup_path: str) -> bool:
    """
    Create a backup of the database.
    
    Args:
        source_db_path: Path to the source database
        backup_path: Path where backup should be created
        
    Returns:
        True if successful, False otherwise
    """
    if not os.path.exists(source_db_path):
        logger.error(f"Source database not found: {source_db_path}")
        return False
    
    # Ensure backup directory exists
    backup_dir = os.path.dirname(backup_path)
    if backup_dir and not os.path.exists(backup_dir):
        os.makedirs(backup_dir)
    
    source_conn = None
    backup_conn = None
    
    try:
        # Get exclusive connections outside the pool
        source_conn = sqlite3.connect(source_db_path)
        backup_conn = sqlite3.connect(backup_path)
        
        # Perform backup
        source_conn.backup(backup_conn)
        
        source_conn.close()
        backup_conn.close()
        
        logger.info(f"Successfully backed up {source_db_path} to {backup_path}")
        return True
    except sqlite3.Error as e:
        logger.error(f"Database backup error: {e}")
        if source_conn:
            source_conn.close()
        if backup_conn:
            backup_conn.close()
        return False
    except Exception as e:
        logger.error(f"Unexpected backup error: {e}")
        if source_conn:
            source_conn.close()
        if backup_conn:
            backup_conn.close()
        return False

def create_table_if_not_exists(db_path: str, table_name: str, schema: str) -> bool:
    """
    Create a table if it doesn't exist.
    
    Args:
        db_path: Path to the SQLite database file
        table_name: Name of the table
        schema: Table schema definition
        
    Returns:
        True if successful, False otherwise
    """
    try:
        query = f"CREATE TABLE IF NOT EXISTS {table_name} ({schema})"
        execute_query(db_path, query, commit=True)
        logger.info(f"Created table '{table_name}' in {db_path}")
        return True
    except sqlite3.Error as e:
        logger.error(f"Error creating table '{table_name}': {e}")
        return False

def table_exists(db_path: str, table_name: str) -> bool:
    """
    Check if a table exists in the database.
    
    Args:
        db_path: Path to the SQLite database file
        table_name: Name of the table to check
        
    Returns:
        True if the table exists, False otherwise
    """
    try:
        result = execute_query(
            db_path,
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,),
            fetch_one=True
        )
        return result is not None
    except Exception:
        return False

def get_tables(db_path: str) -> List[str]:
    """
    Get all tables in the database.
    
    Args:
        db_path: Path to the SQLite database file
        
    Returns:
        List of table names
    """
    try:
        result = execute_query(
            db_path,
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
        return [row['name'] for row in result] if result else []
    except Exception as e:
        logger.error(f"Error getting tables for {db_path}: {e}")
        return []

def search_database(
    db_path: str, 
    table_name: str, 
    search_term: str, 
    columns: List[str],
    limit: int = 100
) -> List[Dict[str, Any]]:
    """
    Perform a simple search across specified columns.
    
    Args:
        db_path: Path to the SQLite database file
        table_name: Table to search
        search_term: Term to search for
        columns: Columns to search in
        limit: Maximum number of results
        
    Returns:
        List of matching rows as dictionaries
    """
    if not columns:
        logger.error("No columns specified for search")
        return []
    
    # Create WHERE clause with OR conditions for each column
    where_clauses = [f"{col} LIKE ?" for col in columns]
    where_clause = " OR ".join(where_clauses)
    
    # Create parameter list with search term for each column
    like_term = f"%{search_term}%"
    parameters = tuple([like_term] * len(columns))
    
    try:
        # Build and execute query
        query = f"SELECT * FROM {table_name} WHERE {where_clause} LIMIT ?"
        parameters = parameters + (limit,)
        
        result = execute_query(db_path, query, parameters)
        
        # Convert sqlite3.Row objects to dictionaries
        return [dict(row) for row in result] if result else []
    except Exception as e:
        logger.error(f"Error searching {table_name} in {db_path}: {e}")
        return []

# Initialize the module
init_logging()


# ============================================
# logging_utils.py
# ============================================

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


# ============================================
# security_utils.py
# ============================================

#!/usr/bin/env python3
"""
Security Utilities for ChatGPT Data Processor

This module provides input validation, sanitization, and other security functions
to protect the application from common vulnerabilities.
"""

import re
import html
import json
import hashlib
import secrets
import logging
import os
import datetime
from urllib.parse import urlparse
from typing import Any, Dict, List, Optional, Tuple, Union

# Get logger
logger = logging.getLogger("chatgpt_security")

class InputValidationError(Exception):
    """Exception raised for input validation errors."""
    pass

def sanitize_html(text: str) -> str:
    """
    Sanitize HTML by escaping special characters.
    
    Args:
        text: Input text that may contain HTML
        
    Returns:
        Sanitized text with HTML escaped
    """
    if text is None:
        return ""
    return html.escape(str(text))

def sanitize_for_sql(value: Any) -> Any:
    """
    Sanitize a value to prevent SQL injection.
    
    Note: Always use parameterized queries instead of string concatenation.
    This is a fallback for cases where parameterization is not possible.
    
    Args:
        value: Input value to sanitize
        
    Returns:
        Sanitized value safe for SQL
    """
    if value is None:
        return None
    
    if isinstance(value, (int, float)):
        return value
    
    # Convert to string and remove potentially dangerous characters
    value_str = str(value)
    return re.sub(r'[^\w\s.,_-]', '', value_str)

def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename to prevent path traversal attacks.
    
    Args:
        filename: Input filename
        
    Returns:
        Sanitized filename
    """
    if not filename:
        return ""
    
    # Remove directory components
    base_filename = os.path.basename(filename)
    
    # Remove potentially dangerous characters
    sanitized = re.sub(r'[^\w\s.,_-]', '', base_filename)
    
    # Ensure the filename is not empty
    if not sanitized:
        sanitized = "file"
    
    return sanitized

def validate_query_param(
    param: Any, 
    param_type: type, 
    required: bool = False,
    min_length: Optional[int] = None,
    max_length: Optional[int] = None,
    pattern: Optional[str] = None
) -> Tuple[bool, Optional[str]]:
    """
    Validate a query parameter.
    
    Args:
        param: Parameter value to validate
        param_type: Expected parameter type
        required: Whether the parameter is required
        min_length: Minimum length (for strings)
        max_length: Maximum length (for strings)
        pattern: Regex pattern to match (for strings)
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check if required
    if required and (param is None or param == ""):
        return False, "This field is required."
    
    # If not required and empty, return valid
    if not required and (param is None or param == ""):
        return True, None
    
    # Check type
    if not isinstance(param, param_type):
        try:
            # Try to convert to the expected type
            if param_type == int:
                int(param)
            elif param_type == float:
                float(param)
            elif param_type == bool:
                param = param.lower() in ('true', 'yes', '1', 'y')
            elif param_type == str:
                str(param)
            else:
                return False, f"Invalid type. Expected {param_type.__name__}."
        except (ValueError, TypeError):
            return False, f"Invalid type. Expected {param_type.__name__}."
    
    # String-specific validations
    if param_type == str and isinstance(param, str):
        # Length checks
        if min_length is not None and len(param) < min_length:
            return False, f"Value must be at least {min_length} characters."
        
        if max_length is not None and len(param) > max_length:
            return False, f"Value must be at most {max_length} characters."
        
        # Pattern check
        if pattern is not None and not re.match(pattern, param):
            return False, "Value does not match the required pattern."
    
    # Integer-specific validations
    elif param_type == int:
        try:
            value = int(param)
            if min_length is not None and value < min_length:
                return False, f"Value must be at least {min_length}."
            
            if max_length is not None and value > max_length:
                return False, f"Value must be at most {max_length}."
        except (ValueError, TypeError):
            return False, "Invalid integer value."
    
    return True, None

def validate_json_input(
    data: Dict[str, Any],
    schema: Dict[str, Dict[str, Any]]
) -> Tuple[bool, Dict[str, str]]:
    """
    Validate JSON input against a schema.
    
    Args:
        data: JSON data to validate
        schema: Validation schema
        
    Returns:
        Tuple of (is_valid, error_messages)
    """
    errors = {}
    
    for field, rules in schema.items():
        # Check required fields
        required = rules.get('required', False)
        
        if required and (field not in data or data[field] is None or data[field] == ""):
            errors[field] = "This field is required."
            continue
        
        # Skip validation if field is not present and not required
        if field not in data or data[field] is None or data[field] == "":
            continue
        
        # Get field value
        value = data[field]
        
        # Check type
        field_type = rules.get('type')
        if field_type:
            if field_type == 'string' and not isinstance(value, str):
                errors[field] = "Must be a string."
                continue
            elif field_type == 'integer':
                try:
                    int(value)
                except (ValueError, TypeError):
                    errors[field] = "Must be an integer."
                    continue
            elif field_type == 'number':
                try:
                    float(value)
                except (ValueError, TypeError):
                    errors[field] = "Must be a number."
                    continue
            elif field_type == 'boolean':
                if not isinstance(value, bool) and not (isinstance(value, str) and value.lower() in ('true', 'false', '0', '1')):
                    errors[field] = "Must be a boolean."
                    continue
            elif field_type == 'array' and not isinstance(value, list):
                errors[field] = "Must be an array."
                continue
            elif field_type == 'object' and not isinstance(value, dict):
                errors[field] = "Must be an object."
                continue
        
        # String-specific validations
        if isinstance(value, str):
            # Min length
            min_length = rules.get('minLength')
            if min_length is not None and len(value) < min_length:
                errors[field] = f"Must be at least {min_length} characters."
                continue
            
            # Max length
            max_length = rules.get('maxLength')
            if max_length is not None and len(value) > max_length:
                errors[field] = f"Must be at most {max_length} characters."
                continue
            
            # Pattern
            pattern = rules.get('pattern')
            if pattern is not None and not re.match(pattern, value):
                errors[field] = "Does not match the required pattern."
                continue
        
        # Number-specific validations
        if field_type in ('integer', 'number'):
            try:
                num_value = float(value)
                
                # Minimum
                minimum = rules.get('minimum')
                if minimum is not None and num_value < minimum:
                    errors[field] = f"Must be at least {minimum}."
                    continue
                
                # Maximum
                maximum = rules.get('maximum')
                if maximum is not None and num_value > maximum:
                    errors[field] = f"Must be at most {maximum}."
                    continue
            except (ValueError, TypeError):
                # Type error should have been caught earlier
                pass
        
        # Array-specific validations
        if isinstance(value, list):
            # Min items
            min_items = rules.get('minItems')
            if min_items is not None and len(value) < min_items:
                errors[field] = f"Must have at least {min_items} items."
                continue
            
            # Max items
            max_items = rules.get('maxItems')
            if max_items is not None and len(value) > max_items:
                errors[field] = f"Must have at most {max_items} items."
                continue
            
            # Items validation
            items = rules.get('items')
            if items is not None and isinstance(items, dict):
                item_type = items.get('type')
                for i, item in enumerate(value):
                    if item_type == 'string' and not isinstance(item, str):
                        errors[f"{field}[{i}]"] = "Must be a string."
                    elif item_type == 'integer':
                        try:
                            int(item)
                        except (ValueError, TypeError):
                            errors[f"{field}[{i}]"] = "Must be an integer."
                    elif item_type == 'number':
                        try:
                            float(item)
                        except (ValueError, TypeError):
                            errors[f"{field}[{i}]"] = "Must be a number."
                    elif item_type == 'boolean' and not isinstance(item, bool):
                        errors[f"{field}[{i}]"] = "Must be a boolean."
                    elif item_type == 'object' and not isinstance(item, dict):
                        errors[f"{field}[{i}]"] = "Must be an object."
    
    return len(errors) == 0, errors

def generate_csrf_token() -> str:
    """
    Generate a CSRF token.
    
    Returns:
        CSRF token string
    """
    return secrets.token_hex(32)

def hash_password(password: str, salt: Optional[str] = None) -> Tuple[str, str]:
    """
    Hash a password with a salt.
    
    Args:
        password: Password to hash
        salt: Optional salt (generated if not provided)
        
    Returns:
        Tuple of (hashed_password, salt)
    """
    if salt is None:
        salt = secrets.token_hex(16)
    
    # Combine password and salt
    salted_password = (password + salt).encode('utf-8')
    
    # Hash the salted password
    hashed = hashlib.sha256(salted_password).hexdigest()
    
    return hashed, salt

def verify_password(password: str, hashed_password: str, salt: str) -> bool:
    """
    Verify a password against a hashed password and salt.
    
    Args:
        password: Password to verify
        hashed_password: Stored hashed password
        salt: Stored salt
        
    Returns:
        True if the password matches, False otherwise
    """
    # Hash the password with the salt
    new_hash, _ = hash_password(password, salt)
    
    # Compare the hashes
    return new_hash == hashed_password

# Basic rate limiting
_request_counts = {}

def check_rate_limit(
    identifier: str,
    max_requests: int = 100,
    window_seconds: int = 60
) -> bool:
    """
    Check if a request should be rate limited.
    
    Args:
        identifier: Request identifier (e.g. IP address)
        max_requests: Maximum number of requests in the time window
        window_seconds: Time window in seconds
        
    Returns:
        True if the request is allowed, False if it should be rate limited
    """
    current_time = int(datetime.datetime.now().timestamp())
    window_start = current_time - window_seconds
    
    # Initialize or update request counts
    if identifier not in _request_counts:
        _request_counts[identifier] = []
    
    # Remove old requests
    _request_counts[identifier] = [
        timestamp for timestamp in _request_counts[identifier] 
        if timestamp >= window_start
    ]
    
    # Check if rate limit exceeded
    if len(_request_counts[identifier]) >= max_requests:
        logger.warning(f"Rate limit exceeded for {identifier}")
        return False
    
    # Add current request
    _request_counts[identifier].append(current_time)
    
    return True

def is_safe_redirect_url(url: str, allowed_hosts: List[str] = None) -> bool:
    """
    Check if a URL is safe to redirect to (prevents open redirect vulnerabilities).
    
    Args:
        url: URL to check
        allowed_hosts: List of allowed hosts, defaults to current host
        
    Returns:
        True if the URL is safe to redirect to, False otherwise
    """
    if not url:
        return False
    
    # Check if it's a relative URL
    if url.startswith('/'):
        return True
    
    # Parse the URL
    parsed_url = urlparse(url)
    
    # No hostname means it's a relative URL
    if not parsed_url.netloc:
        return True
    
    # Check if the host is in the allowed hosts
    if allowed_hosts and parsed_url.netloc in allowed_hosts:
        return True
    
    return False


# ============================================
# config_utils.py
# ============================================

#!/usr/bin/env python3
"""
Configuration Utilities for ChatGPT Data Processor

This module provides centralized configuration management with support
for different environments and configuration validation.
"""

import os
import