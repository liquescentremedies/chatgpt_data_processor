# Database Schema

This component defines the enhanced SQLite database schema for the ChatGPT Data Processor, with a focus on neurodivergent-friendly analysis.

## Key Features

- Conversation metadata storage
- Message content and role tracking
- Pattern detection results storage
- Cognitive analysis metrics
- Sentiment and emotion tracking
- User preferences and settings
- Analysis results caching

## Implementation

```python
#!/usr/bin/env python3
"""
Enhanced Database Schema for ChatGPT Data Processor

This module defines the SQLite database schema for storing conversation data,
analysis results, and neurodivergent-focused metrics.
"""

import sqlite3
import logging
import os
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

# Try to import database utilities if available
try:
    from database_utils import get_db_connection, create_table_if_not_exists
except ImportError:
    # Fallback implementations if database_utils is not available
    def get_db_connection(db_path: str, row_factory: bool = True) -> sqlite3.Connection:
        """Get a database connection."""
        conn = sqlite3.connect(db_path)
        if row_factory:
            conn.row_factory = sqlite3.Row
        return conn
    
    def create_table_if_not_exists(db_path: str, table_name: str, schema: str) -> bool:
        """Create a table if it doesn't exist."""
        conn = get_db_connection(db_path)
        try:
            cursor = conn.cursor()
            cursor.execute(f"CREATE TABLE IF NOT EXISTS {table_name} ({schema})")
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error creating table {table_name}: {e}")
            return False
        finally:
            conn.close()

class DatabaseSchema:
    """Manages the database schema for the ChatGPT Data Processor."""
    
    # Table schemas
    CONVERSATIONS_SCHEMA = """
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        create_time TEXT NOT NULL,
        update_time TEXT NOT NULL,
        source TEXT,
        model TEXT,
        total_tokens INTEGER DEFAULT 0,
        metadata TEXT
    """
    
    MESSAGES_SCHEMA = """
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id INTEGER NOT NULL,
        content TEXT NOT NULL,
        role TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        tokens INTEGER DEFAULT 0,
        FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
    """
    
    PATTERNS_SCHEMA = """
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        message_id INTEGER NOT NULL,
        pattern_type TEXT NOT NULL,
        pattern_data TEXT NOT NULL,
        confidence REAL DEFAULT 0.0,
        FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE CASCADE
    """
    
    COGNITIVE_METRICS_SCHEMA = """
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        message_id INTEGER NOT NULL,
        hyperfocus_score REAL DEFAULT 0.0,
        executive_function_score REAL DEFAULT 0.0,
        emotional_regulation_score REAL DEFAULT 0.0,
        social_interaction_score REAL DEFAULT 0.0,
        sensory_processing_score REAL DEFAULT 0.0,
        special_interest_score REAL DEFAULT 0.0,
        cognitive_load_score REAL DEFAULT 0.0,
        timestamp TEXT NOT NULL,
        FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE CASCADE
    """
    
    SENTIMENT_SCHEMA = """
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        message_id INTEGER NOT NULL,
        sentiment_score REAL NOT NULL,
        positive_score REAL DEFAULT 0.0,
        negative_score REAL DEFAULT 0.0,
        neutral_score REAL DEFAULT 0.0,
        emotions TEXT,
        timestamp TEXT NOT NULL,
        FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE CASCADE
    """
    
    TOPICS_SCHEMA = """
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id INTEGER NOT NULL,
        topic TEXT NOT NULL,
        relevance_score REAL DEFAULT 0.0,
        first_message_id INTEGER,
        last_message_id INTEGER,
        FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
        FOREIGN KEY (first_message_id) REFERENCES messages(id) ON DELETE SET NULL,
        FOREIGN KEY (last_message_id) REFERENCES messages(id) ON DELETE SET NULL
    """
    
    USER_PREFERENCES_SCHEMA = """
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        preference_key TEXT NOT NULL UNIQUE,
        preference_value TEXT NOT NULL,
        preference_type TEXT NOT NULL,
        update_time TEXT NOT NULL
    """
    
    ANALYSIS_CACHE_SCHEMA = """
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id INTEGER NOT NULL,
        analysis_type TEXT NOT NULL,
        analysis_data TEXT NOT NULL,
        create_time TEXT NOT NULL,
        FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
    """
    
    def __init__(self, db_path: str):
        """
        Initialize the database schema.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
        self.logger = logging.getLogger("database_schema")
        self.logger.setLevel(logging.INFO)
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def initialize_database(self) -> bool:
        """
        Initialize the database with all required tables.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create database directory if it doesn't exist
            os.makedirs(os.path.dirname(os.path.abspath(self.db_path)), exist_ok=True)
            
            # Create tables
            tables = {
                "conversations": self.CONVERSATIONS_SCHEMA,
                "messages": self.MESSAGES_SCHEMA,
                "patterns": self.PATTERNS_SCHEMA,
                "cognitive_metrics": self.COGNITIVE_METRICS_SCHEMA,
                "sentiment": self.SENTIMENT_SCHEMA,
                "topics": self.TOPICS_SCHEMA,
                "user_preferences": self.USER_PREFERENCES_SCHEMA,
                "analysis_cache": self.ANALYSIS_CACHE_SCHEMA
            }
            
            for table_name, schema in tables.items():
                if not create_table_if_not_exists(self.db_path, table_name, schema):
                    self.logger.error(f"Failed to create table: {table_name}")
                    return False
            
            self.logger.info(f"Database initialized successfully at {self.db_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error initializing database: {e}")
            return False
    
    def create_indices(self) -> bool:
        """
        Create indices for better query performance.
        
        Returns:
            True if successful, False otherwise
        """
        indices = [
            "CREATE INDEX IF NOT EXISTS idx_messages_conversation_id ON messages(conversation_id)",
            "CREATE INDEX IF NOT EXISTS idx_patterns_message_id ON patterns(message_id)",
            "CREATE INDEX IF NOT EXISTS idx_patterns_type ON patterns(pattern_type)",
            "CREATE INDEX IF NOT EXISTS idx_cognitive_metrics_message_id ON cognitive_metrics(message_id)",
            "CREATE INDEX IF NOT EXISTS idx_sentiment_message_id ON sentiment(message_id)",
            "CREATE INDEX IF NOT EXISTS idx_topics_conversation_id ON topics(conversation_id)",
            "CREATE INDEX IF NOT EXISTS idx_analysis_cache_conversation_id ON analysis_cache(conversation_id)",
            "CREATE INDEX IF NOT EXISTS idx_analysis_cache_type ON analysis_cache(analysis_type)"
        ]
        
        conn = get_db_connection(self.db_path)
        try:
            cursor = conn.cursor()
            for index_sql in indices:
                cursor.execute(index_sql)
            conn.commit()
            self.logger.info("Database indices created successfully")
            return True
        except sqlite3.Error as e:
            self.logger.error(f"Error creating indices: {e}")
            return False
        finally:
            conn.close()
    
    def get_schema_version(self) -> int:
        """
        Get the current schema version.
        
        Returns:
            Schema version number
        """
        conn = get_db_connection(self.db_path)
        try:
            # Create version table if it doesn't exist
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS schema_version (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    version INTEGER NOT NULL,
                    update_time TEXT NOT NULL
                )
            """)
            
            # Get current version
            cursor.execute("SELECT version FROM schema_version ORDER BY id DESC LIMIT 1")
            result = cursor.fetchone()
            
            if result:
                return result[0]
            else:
                # Initialize version if not present
                current_time = datetime.now().isoformat()
                cursor.execute(
                    "INSERT INTO schema_version (version, update_time) VALUES (?, ?)",
                    (1, current_time)
                )
                conn.commit()
                return 1
                
        except sqlite3.Error as e:
            self.logger.error(f"Error getting schema version: {e}")
            return 0
        finally:
            conn.close()
    
    def update_schema_version(self, version: int) -> bool:
        """
        Update the schema version.
        
        Args:
            version: New schema version
            
        Returns:
            True if successful, False otherwise
        """
        conn = get_db_connection(self.db_path)
        try:
            current_time = datetime.now().isoformat()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO schema_version (version, update_time) VALUES (?, ?)",
                (version, current_time)
            )
            conn.commit()
            self.logger.info(f"Schema version updated to {version}")
            return True
        except sqlite3.Error as e:
            self.logger.error(f"Error updating schema version: {e}")
            return False
        finally:
            conn.close()
    
    def migrate_schema(self, target_version: int) -> bool:
        """
        Migrate the database schema to a target version.
        
        Args:
            target_version: Target schema version
            
        Returns:
            True if successful, False otherwise
        """
        current_version = self.get_schema_version()
        
        if current_version == target_version:
            self.logger.info(f"Schema already at version {target_version}")
            return True
        
        if current_version > target_version:
            self.logger.error(f"Cannot downgrade schema from version {current_version} to {target_version}")
            return False
        
        # Apply migrations sequentially
        for version in range(current_version + 1, target_version + 1):
            migration_method = getattr(self, f"_migrate_to_v{version}", None)
            
            if migration_method:
                self.logger.info(f"Migrating schema to version {version}")
                if not migration_method():
                    self.logger.error(f"Migration to version {version} failed")
                    return False
                
                # Update version after successful migration
                if not self.update_schema_version(version):
                    return False
            else:
                self.logger.error(f"Migration method for version {version} not found")
                return False
        
        return True
    
    def _migrate_to_v2(self) -> bool:
        """
        Migrate schema from v1 to v2.
        
        Returns:
            True if successful, False otherwise
        """
        conn = get_db_connection(self.db_path)
        try:
            cursor = conn.cursor()
            
            # Example migration: Add a new column to conversations table
            cursor.execute("ALTER TABLE conversations ADD COLUMN context_window INTEGER DEFAULT 0")
            
            conn.commit()
            return True
        except sqlite3.Error as e:
            self.logger.error(f"Error in migration to v2: {e}")
            return False
        finally:
            conn.close()
```

## Table Descriptions

### Conversations Table
Stores metadata about each conversation:
- `id`: Unique identifier
- `title`: Conversation title
- `create_time`: Creation timestamp
- `update_time`: Last update timestamp
- `source`: Source of the conversation (e.g., "ChatGPT", "Claude")
- `model`: AI model used (e.g., "gpt-4", "claude-3-opus")
- `total_tokens`: Total tokens in the conversation
- `metadata`: Additional JSON metadata

### Messages Table
Stores individual messages within conversations:
- `id`: Unique identifier
- `conversation_id`: Foreign key to conversations table
- `content`: Message text content
- `role`: Message role (e.g., "user", "assistant", "system")
- `timestamp`: Message timestamp
- `tokens`: Token count for this message

### Patterns Table
Stores detected neurodivergent patterns:
- `id`: Unique identifier
- `message_id`: Foreign key to messages table
- `pattern_type`: Type of pattern (e.g., "hyperfocus", "executive_function")
- `pattern_data`: JSON data with pattern details
- `confidence`: Confidence score (0.0-1.0)

### Cognitive Metrics Table
Stores cognitive analysis metrics:
- `id`: Unique identifier
- `message_id`: Foreign key to messages table
- `hyperfocus_score`: Hyperfocus detection score
- `executive_function_score`: Executive function score
- `emotional_regulation_score`: Emotional regulation score
- `social_interaction_score`: Social interaction score
- `sensory_processing_score`: Sensory processing score
- `special_interest_score`: Special interest score
- `cognitive_load_score`: Cognitive load estimate
- `timestamp`: Analysis timestamp

### Sentiment Table
Stores sentiment analysis results:
- `id`: Unique identifier
- `message_id`: Foreign key to messages table
- `sentiment_score`: Overall sentiment score (-1.0 to 1.0)
- `positive_score`: Positive sentiment score (0.0-1.0)
- `negative_score`: Negative sentiment score (0.0-1.0)
- `neutral_score`: Neutral sentiment score (0.0-1.0)
- `emotions`: JSON array of detected emotions
- `timestamp`: Analysis timestamp

### Topics Table
Stores topic analysis results:
- `id`: Unique identifier
- `conversation_id`: Foreign key to conversations table
- `topic`: Topic name or description
- `relevance_score`: Topic relevance score (0.0-1.0)
- `first_message_id`: First message where topic appears
- `last_message_id`: Last message where topic appears

### User Preferences Table
Stores user preferences and settings:
- `id`: Unique identifier
- `preference_key`: Preference key name
- `preference_value`: Preference value
- `preference_type`: Data type (e.g., "string", "integer", "boolean", "json")
- `update_time`: Last update timestamp

### Analysis Cache Table
Stores cached analysis results:
- `id`: Unique identifier
- `conversation_id`: Foreign key to conversations table
- `analysis_type`: Type of analysis (e.g., "summary", "topic_clustering")
- `analysis_data`: JSON data with analysis results
- `create_time`: Creation timestamp

## Usage Example

```python
# Import the database schema
from database_schema import DatabaseSchema

# Initialize the database schema
db_path = "chatgpt_data.db"
schema = DatabaseSchema(db_path)

# Create all tables and indices
if schema.initialize_database():
    schema.create_indices()
    print(f"Database initialized successfully at {db_path}")

# Check schema version
version = schema.get_schema_version()
print(f"Current schema version: {version}")

# Migrate schema if needed
if version < 2:
    if schema.migrate_schema(2):
        print("Schema migrated successfully to version 2")
```

## Integration Points

- **Database Utilities**: Uses the database utilities for connection handling and transaction management
- **Pattern Detector**: Stores pattern detection results in the patterns and cognitive_metrics tables
- **NLP Pipeline**: Provides schema for storing NLP analysis results
- **Main Application**: Centralizes data storage for the entire application
