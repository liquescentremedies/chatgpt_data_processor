# Database Utilities

This component provides database management utilities for the ChatGPT Data Processor, including connection pooling, transaction management, and schema operations.

## Key Features

- Thread-safe connection pooling
- Transaction management with automatic rollback on error
- Database backup and restore functionality
- Schema validation and migration support
- Parameterized query execution to prevent SQL injection

## Implementation

```python
#!/usr/bin/env python3
"""
Database Utilities for ChatGPT Data Processor

This module provides database management utilities including connection pooling,
transaction management, and schema operations.
"""

import sqlite3
import logging
import os
import threading
import shutil
from typing import Dict, Any, Optional, List, Tuple, Union
from datetime import datetime

# Connection pool to reuse database connections
_connection_pools = {}
# Thread lock for connection pool access
_pool_locks = {}
# Logger instances
_loggers = {}

def get_db_connection(db_path: str, row_factory: bool = True) -> sqlite3.Connection:
    """
    Get a database connection from the connection pool.
    
    Args:
        db_path: Path to the SQLite database file
        row_factory: Whether to use the row factory for dict-like row access
        
    Returns:
        SQLite connection
    """
    # Create the database directory if it doesn't exist
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    
    # Initialize connection pool for this database if needed
    if db_path not in _connection_pools:
        _connection_pools[db_path] = {}
        _pool_locks[db_path] = threading.Lock()
    
    # Get thread-specific connection
    thread_id = threading.get_ident()
    
    with _pool_locks[db_path]:
        if thread_id not in _connection_pools[db_path]:
            try:
                conn = sqlite3.connect(db_path, check_same_thread=False)
                if row_factory:
                    conn.row_factory = sqlite3.Row
                
                # Enable foreign keys
                conn.execute("PRAGMA foreign_keys = ON")
                
                _connection_pools[db_path][thread_id] = conn
            except sqlite3.Error as e:
                logger = logging.getLogger("db_utils")
                logger.error(f"Error connecting to database {db_path}: {e}")
                raise
    
    return _connection_pools[db_path][thread_id]

def close_db_connections(db_path: Optional[str] = None) -> None:
    """
    Close database connections.
    
    Args:
        db_path: Path to specific database to close, or None to close all
    """
    if db_path:
        if db_path in _connection_pools:
            with _pool_locks[db_path]:
                for thread_id, conn in _connection_pools[db_path].items():
                    conn.close()
                _connection_pools[db_path].clear()
    else:
        for path in list(_connection_pools.keys()):
            with _pool_locks[path]:
                for thread_id, conn in _connection_pools[path].items():
                    conn.close()
                _connection_pools[path].clear()

def execute_transaction(db_path: str, queries: List[Tuple[str, Tuple]]) -> bool:
    """
    Execute multiple queries as a single transaction.
    
    Args:
        db_path: Path to the database
        queries: List of (query, params) tuples
        
    Returns:
        True if successful, False otherwise
    """
    conn = get_db_connection(db_path)
    
    try:
        with conn:  # This automatically manages transactions
            for query, params in queries:
                conn.execute(query, params)
        return True
    except sqlite3.Error as e:
        logger = logging.getLogger("db_utils")
        logger.error(f"Transaction failed: {e}")
        return False

def backup_database(db_path: str, backup_path: Optional[str] = None) -> bool:
    """
    Create a backup of the database.
    
    Args:
        db_path: Path to the database to backup
        backup_path: Path for the backup file, or None to use auto-generated name
        
    Returns:
        True if successful, False otherwise
    """
    if not backup_path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = os.path.join(os.path.dirname(db_path), "backups")
        os.makedirs(backup_dir, exist_ok=True)
        backup_path = os.path.join(
            backup_dir, 
            f"{os.path.basename(db_path)}.{timestamp}.bak"
        )
    
    # Close all connections to ensure a clean backup
    close_db_connections(db_path)
    
    # Create a new connection for backup
    try:
        source_conn = sqlite3.connect(db_path)
        backup_conn = sqlite3.connect(backup_path)
        
        source_conn.backup(backup_conn)
        
        source_conn.close()
        backup_conn.close()
        
        return True
    except Exception as e:
        logger = logging.getLogger("db_utils")
        logger.error(f"Database backup failed: {e}")
        if source_conn:
            source_conn.close()
        if backup_conn:
            backup_conn.close()
        return False

def create_table_if_not_exists(db_path: str, table_name: str, schema: str) -> bool:
    """
    Create a table if it doesn't exist.
    
    Args:
        db_path: Path to the database
        table_name: Name of the table to create
        schema: SQL schema for the table
        
    Returns:
        True if successful, False otherwise
    """
    conn = get_db_connection(db_path)
    
    try:
        cursor = conn.cursor()
        cursor.execute(f"CREATE TABLE IF NOT EXISTS {table_name} ({schema})")
        conn.commit()
        return True
    except sqlite3.Error as e:
        logger = logging.getLogger("db_utils")
        logger.error(f"Error creating table {table_name}: {e}")
        return False

def get_logger(name: str, log_level=logging.INFO, log_file: Optional[str] = None) -> logging.Logger:
    """
    Get a configured logger.
    
    Args:
        name: Logger name
        log_level: Logging level
        log_file: Optional file to log to
        
    Returns:
        Configured logger
    """
    # Return existing logger if already configured
    if name in _loggers:
        return _loggers[name]
    
    logger = logging.getLogger(name)
    logger.setLevel(log_level)
    
    # Clear existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Create console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    
    # Create formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(formatter)
    
    # Add console handler to logger
    logger.addHandler(console_handler)
    
    # Add file handler if specified
    if log_file:
        os.makedirs(os.path.dirname(os.path.abspath(log_file)), exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    # Store logger for reuse
    _loggers[name] = logger
    
    return logger
```

## Usage Example

```python
# Import the database utilities
from database_utils import get_db_connection, execute_transaction, get_logger

# Get a logger
logger = get_logger("my_app", log_level=logging.DEBUG)

# Get a database connection
db_path = "chatgpt_data.db"
conn = get_db_connection(db_path)

# Execute a transaction
queries = [
    ("INSERT INTO conversations (title, create_time) VALUES (?, ?)", 
     ("My Conversation", "2025-03-15T12:00:00")),
    ("INSERT INTO messages (conversation_id, content, role) VALUES (?, ?, ?)",
     (1, "Hello, how can I help you?", "assistant"))
]

success = execute_transaction(db_path, queries)
if success:
    logger.info("Transaction completed successfully")
else:
    logger.error("Transaction failed")
```

## Integration Points

- **Database Schema**: Works with the enhanced database schema for neurodivergent-focused analysis
- **JSON Parser**: Provides connection handling for the JSON parser to store parsed conversations
- **NLP Pipeline**: Supports the NLP pipeline's database operations for storing analysis results
- **Main Application**: Centralizes database access for the main application
