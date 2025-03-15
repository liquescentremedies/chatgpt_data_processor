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

import os
from urllib.parse import urlparse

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