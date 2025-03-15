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
