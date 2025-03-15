#!/usr/bin/env python3
"""
Enhanced Database Schema for ChatGPT Data Processor

This module defines an enhanced SQLite database schema for storing ChatGPT conversation data
with additional tables and fields designed specifically for neurodivergent-focused analysis.

The schema includes tables for:
- Conversations (metadata, topics, cognitive patterns)
- Messages (with enhanced metadata)
- Topics and interests (tracking special interests)
- Emotional patterns (tracking emotional states)
- Cognitive patterns (tracking focus, complexity)
- Executive function metrics (task tracking, planning)
"""

import sqlite3
import logging
import os
from typing import List, Dict, Any, Optional, Tuple


class DatabaseSchema:
    """Manages the enhanced database schema for the ChatGPT Data Processor."""
    
    def __init__(self, db_path: str, log_level=logging.INFO):
        """
        Initialize the database schema manager.
        
        Args:
            db_path: Path to the SQLite database file
            log_level: Logging level
        """
        self.db_path = db_path
        self.logger = logging.getLogger("chatgpt_db_schema")
        self.logger.setLevel(log_level)
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def init_database(self) -> bool:
        """
        Initialize the database with enhanced schema.
        
        Returns:
            True if successful, False otherwise
        """
        if os.path.exists(self.db_path):
            self.logger.info(f"Database already exists at {self.db_path}")
            return self.upgrade_schema()
        
        self.logger.info(f"Creating new database at {self.db_path}")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Enable foreign keys
            cursor.execute("PRAGMA foreign_keys = ON")
            
            # Create the base tables
            self._create_metadata_table(cursor)
            self._create_conversations_table(cursor)
            self._create_messages_table(cursor)
            self._create_topics_table(cursor)
            self._create_conversation_topics_table(cursor)
            self._create_emotional_patterns_table(cursor)
            self._create_cognitive_patterns_table(cursor)
            self._create_executive_function_table(cursor)
            self._create_tasks_table(cursor)
            
            # Create indices for performance
            self._create_indices(cursor)
            
            # Create the FTS tables for full-text search
            self._create_fts_tables(cursor)
            
            # Record schema version
            cursor.execute(
                "INSERT INTO metadata (key, value) VALUES (?, ?)",
                ("schema_version", "1.0")
            )
            
            conn.commit()
            conn.close()
            
            self.logger.info("Database schema created successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error creating database schema: {e}")
            if conn:
                conn.rollback()
                conn.close()
            return False
    
    def upgrade_schema(self) -> bool:
        """
        Upgrade existing database to the latest schema version.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get current schema version
            try:
                cursor.execute("SELECT value FROM metadata WHERE key = 'schema_version'")
                current_version = cursor.fetchone()[0]
            except:
                # If metadata table doesn't exist or no version found
                current_version = "0.0"
            
            self.logger.info(f"Current schema version: {current_version}")
            
            # Perform upgrades based on current version
            if current_version == "0.0":
                # Upgrading from original schema
                self._upgrade_from_original(cursor)
                current_version = "1.0"
            
            # Add future version upgrades here
            # if current_version == "1.0":
            #     self._upgrade_to_1_1(cursor)
            #     current_version = "1.1"
            
            # Update schema version
            try:
                cursor.execute("UPDATE metadata SET value = ? WHERE key = 'schema_version'", ("1.0",))
            except:
                # If metadata table doesn't exist
                self._create_metadata_table(cursor)
                cursor.execute("INSERT INTO metadata (key, value) VALUES (?, ?)", ("schema_version", "1.0"))
            
            conn.commit()
            conn.close()
            
            self.logger.info(f"Database schema upgraded to version 1.0")
            return True
            
        except Exception as e:
            self.logger.error(f"Error upgrading database schema: {e}")
            if conn:
                conn.rollback()
                conn.close()
            return False
    
    def _create_metadata_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the metadata table."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS metadata (
            id INTEGER PRIMARY KEY,
            key TEXT NOT NULL UNIQUE,
            value TEXT NOT NULL,
            description TEXT
        )
        ''')
    
    def _create_conversations_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the enhanced conversations table."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY,
            conversation_id TEXT UNIQUE,
            title TEXT NOT NULL,
            create_time TIMESTAMP,
            update_time TIMESTAMP,
            model TEXT,
            
            -- Enhanced metadata
            word_count INTEGER NOT NULL DEFAULT 0,
            message_count INTEGER NOT NULL DEFAULT 0,
            user_message_count INTEGER NOT NULL DEFAULT 0,
            assistant_message_count INTEGER NOT NULL DEFAULT 0,
            avg_complexity REAL,
            
            -- Cognitive pattern metrics
            question_count INTEGER NOT NULL DEFAULT 0,
            list_count INTEGER NOT NULL DEFAULT 0,
            code_block_count INTEGER NOT NULL DEFAULT 0,
            hyperfocus_indicators INTEGER NOT NULL DEFAULT 0,
            topic_shifts INTEGER NOT NULL DEFAULT 0,
            
            -- Sensory processing indicators
            sensory_descriptors_count INTEGER NOT NULL DEFAULT 0,
            visual_descriptor_count INTEGER NOT NULL DEFAULT 0,
            auditory_descriptor_count INTEGER NOT NULL DEFAULT 0,
            tactile_descriptor_count INTEGER NOT NULL DEFAULT 0,
            
            -- Emotional pattern metrics
            emotional_intensity REAL,
            uncertainty_markers INTEGER NOT NULL DEFAULT 0,
            certainty_markers INTEGER NOT NULL DEFAULT 0,
            
            -- Full text for search
            full_text TEXT,
            
            -- Source tracking
            source TEXT,
            source_id TEXT,
            
            -- Import metadata
            imported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_analyzed TIMESTAMP
        )
        ''')
    
    def _create_messages_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the enhanced messages table."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY,
            conversation_id INTEGER NOT NULL,
            message_id TEXT,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            create_time TIMESTAMP,
            
            -- Enhanced metadata
            word_count INTEGER NOT NULL DEFAULT 0,
            sentence_count INTEGER NOT NULL DEFAULT 0,
            question_count INTEGER NOT NULL DEFAULT 0,
            complexity REAL,
            
            -- Additional markers
            list_count INTEGER NOT NULL DEFAULT 0,
            code_block_count INTEGER NOT NULL DEFAULT 0,
            emotional_markers TEXT,
            
            -- Task extraction
            contains_task INTEGER NOT NULL DEFAULT 0,
            
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
        )
        ''')
    
    def _create_topics_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the topics/interests table."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS topics (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            is_special_interest INTEGER NOT NULL DEFAULT 0,
            first_appearance TIMESTAMP,
            last_appearance TIMESTAMP,
            occurrence_count INTEGER NOT NULL DEFAULT 0,
            related_topics TEXT,  -- JSON array of related topic IDs
            intensity_score REAL NOT NULL DEFAULT 1.0,
            engagement_duration INTEGER, -- Total time spent on topic in seconds
            context_switches INTEGER NOT NULL DEFAULT 0 -- Number of times returned to topic
        )
        ''')
    
    def _create_conversation_topics_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the mapping table between conversations and topics."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversation_topics (
            id INTEGER PRIMARY KEY,
            conversation_id INTEGER NOT NULL,
            topic_id INTEGER NOT NULL,
            relevance_score REAL NOT NULL DEFAULT 1.0,
            is_primary INTEGER NOT NULL DEFAULT 0,
            
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
            FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE,
            UNIQUE(conversation_id, topic_id)
        )
        ''')
    
    def _create_emotional_patterns_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the emotional patterns table."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS emotional_patterns (
            id INTEGER PRIMARY KEY,
            conversation_id INTEGER NOT NULL,
            timestamp TIMESTAMP,
            emotion TEXT NOT NULL,
            intensity REAL NOT NULL,
            context TEXT,
            message_id INTEGER,
            
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
            FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE SET NULL
        )
        ''')
    
    def _create_cognitive_patterns_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the cognitive patterns table."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS cognitive_patterns (
            id INTEGER PRIMARY KEY,
            conversation_id INTEGER NOT NULL,
            timestamp TIMESTAMP,
            pattern_type TEXT NOT NULL,
            intensity REAL NOT NULL,
            duration INTEGER,  -- Duration in seconds
            context TEXT,
            message_id INTEGER,
            
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
            FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE SET NULL
        )
        ''')
    
    def _create_executive_function_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the executive function metrics table."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS executive_function (
            id INTEGER PRIMARY KEY,
            conversation_id INTEGER NOT NULL,
            timestamp TIMESTAMP,
            metric_type TEXT NOT NULL,
            value REAL NOT NULL,
            context TEXT,
            message_id INTEGER,
            
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
            FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE SET NULL
        )
        ''')
    
    def _create_tasks_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the tasks extraction table."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY,
            conversation_id INTEGER NOT NULL,
            message_id INTEGER,
            task_text TEXT NOT NULL,
            is_completed INTEGER NOT NULL DEFAULT 0,
            priority INTEGER NOT NULL DEFAULT 0,
            extracted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP,
            due_date TIMESTAMP,
            
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
            FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE SET NULL
        )
        ''')
    
    def _create_indices(self, cursor: sqlite3.Cursor) -> None:
        """Create indices for better query performance."""
        # Conversations indices
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversations_create_time ON conversations(create_time)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversations_model ON conversations(model)")
        
        # Messages indices
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_messages_conversation_id ON messages(conversation_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_messages_role ON messages(role)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_messages_create_time ON messages(create_time)")
        
        # Topics indices
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_topics_name ON topics(name)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_topics_special_interest ON topics(is_special_interest)")
        
        # Conversation-topics indices
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conv_topics_conv_id ON conversation_topics(conversation_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conv_topics_topic_id ON conversation_topics(topic_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conv_topics_primary ON conversation_topics(is_primary)")
        
        # Patterns indices
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_emotional_patterns_conv_id ON emotional_patterns(conversation_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_cognitive_patterns_conv_id ON cognitive_patterns(conversation_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_executive_function_conv_id ON executive_function(conversation_id)")
        
        # Tasks indices
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_conv_id ON tasks(conversation_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_completed ON tasks(is_completed)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_due_date ON tasks(due_date)")
        
        # Add additional performance indices for new features
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversations_sensory ON conversations(sensory_descriptors_count)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_topics_intensity ON topics(intensity_score)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_messages_complexity ON messages(complexity)")
    
    def _create_fts_tables(self, cursor: sqlite3.Cursor) -> None:
        """Create FTS (Full-Text Search) virtual tables."""
        # Check if the SQLite version supports FTS5
        try:
            cursor.execute("SELECT sqlite_version()")
            version = cursor.fetchone()[0]
            
            if int(version.split('.')[0]) >= 3 and int(version.split('.')[1]) >= 9:
                # Use FTS5 for better performance and features
                cursor.execute('''
                CREATE VIRTUAL TABLE IF NOT EXISTS conversations_fts USING fts5(
                    title, 
                    full_text,
                    content=conversations,
                    content_rowid=id
                )
                ''')
                
                # Triggers to keep FTS index up to date
                cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS conversations_ai AFTER INSERT ON conversations BEGIN
                    INSERT INTO conversations_fts(rowid, title, full_text)
                    VALUES (new.id, new.title, new.full_text);
                END
                ''')
                
                cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS conversations_ad AFTER DELETE ON conversations BEGIN
                    INSERT INTO conversations_fts(conversations_fts, rowid, title, full_text)
                    VALUES('delete', old.id, old.title, old.full_text);
                END
                ''')
                
                cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS conversations_au AFTER UPDATE ON conversations BEGIN
                    INSERT INTO conversations_fts(conversations_fts, rowid, title, full_text)
                    VALUES('delete', old.id, old.title, old.full_text);
                    INSERT INTO conversations_fts(rowid, title, full_text)
                    VALUES (new.id, new.title, new.full_text);
                END
                ''')
                
                # Messages FTS
                cursor.execute('''
                CREATE VIRTUAL TABLE IF NOT EXISTS messages_fts USING fts5(
                    content,
                    content=messages,
                    content_rowid=id
                )
                ''')
                
                # Triggers for messages FTS
                cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS messages_ai AFTER INSERT ON messages BEGIN
                    INSERT INTO messages_fts(rowid, content)
                    VALUES (new.id, new.content);
                END
                ''')
                
                cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS messages_ad AFTER DELETE ON messages BEGIN
                    INSERT INTO messages_fts(messages_fts, rowid, content)
                    VALUES('delete', old.id, old.content);
                END
                ''')
                
                cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS messages_au AFTER UPDATE ON messages BEGIN
                    INSERT INTO messages_fts(messages_fts, rowid, content)
                    VALUES('delete', old.id, old.content);
                    INSERT INTO messages_fts(rowid, content)
                    VALUES (new.id, new.content);
                END
                ''')
                
            else:
                # Fallback to FTS4 for older SQLite versions
                self.logger.warning("SQLite version < 3.9, using FTS4 instead of FTS5")
                
                cursor.execute('''
                CREATE VIRTUAL TABLE IF NOT EXISTS conversations_fts USING fts4(
                    title, 
                    full_text,
                    content=conversations,
                    notindexed=id
                )
                ''')
                
                cursor.execute('''
                CREATE VIRTUAL TABLE IF NOT EXISTS messages_fts USING fts4(
                    content,
                    content=messages,
                    notindexed=id
                )
                ''')
                
        except Exception as e:
            self.logger.error(f"Error creating FTS tables: {e}")
            # Create simple indices as fallback
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversations_title ON conversations(title)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_messages_content ON messages(content)")
    
    def _upgrade_from_original(self, cursor: sqlite3.Cursor) -> None:
        """
        Upgrade from the original schema to version 1.0.
        
        Handles migrating data from old table structures if they exist.
        """
        # Check if old tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='files'")
        has_files_table = cursor.fetchone() is not None
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='dialogue'")
        has_dialogue_table = cursor.fetchone() is not None
        
        # Create new schema tables
        self._create_metadata_table(cursor)
        self._create_conversations_table(cursor)
        self._create_messages_table(cursor)
        self._create_topics_table(cursor)
        self._create_conversation_topics_table(cursor)
        self._create_emotional_patterns_table(cursor)
        self._create_cognitive_patterns_table(cursor)
        self._create_executive_function_table(cursor)
        self._create_tasks_table(cursor)
        self._create_indices(cursor)
        self._create_fts_tables(cursor)
        
        # Migrate data if old tables exist
        if has_files_table:
            self.logger.info("Migrating data from 'files' table...")
            cursor.execute('''
            INSERT INTO conversations (
                conversation_id, title, full_text, source, source_id, imported_at
            )
            SELECT 
                'file_' || id, 
                filename, 
                text_content, 
                'files', 
                id,
                CURRENT_TIMESTAMP
            FROM files
            ''')
        
        if has_dialogue_table:
            self.logger.info("Migrating data from 'dialogue' table...")
            cursor.execute('''
            INSERT INTO conversations (
                conversation_id, title, full_text, source, source_id, imported_at
            )
            SELECT 
                'dialogue_' || id, 
                SUBSTR(user_ChatGPT_PAIR, 1, 50), 
                user_ChatGPT_PAIR, 
                'dialogue', 
                id,
                CURRENT_TIMESTAMP
            FROM dialogue
            ''')
        
        # Add sensory processing columns
        cursor.execute("ALTER TABLE conversations ADD COLUMN sensory_descriptors_count INTEGER NOT NULL DEFAULT 0")
        cursor.execute("ALTER TABLE conversations ADD COLUMN visual_descriptor_count INTEGER NOT NULL DEFAULT 0")
        cursor.execute("ALTER TABLE conversations ADD COLUMN auditory_descriptor_count INTEGER NOT NULL DEFAULT 0")
        cursor.execute("ALTER TABLE conversations ADD COLUMN tactile_descriptor_count INTEGER NOT NULL DEFAULT 0")
        
        # Add topic intensity metrics
        cursor.execute("ALTER TABLE topics ADD COLUMN intensity_score REAL NOT NULL DEFAULT 1.0")
        cursor.execute("ALTER TABLE topics ADD COLUMN engagement_duration INTEGER")
        cursor.execute("ALTER TABLE topics ADD COLUMN context_switches INTEGER NOT NULL DEFAULT 0")
        
        self.logger.info("Successfully upgraded from original schema")
    
    def add_conversation_stats_table(self, cursor: sqlite3.Cursor) -> None:
        """Add a table for aggregated conversation statistics over time."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversation_stats (
            id INTEGER PRIMARY KEY,
            date DATE NOT NULL,
            total_conversations INTEGER NOT NULL DEFAULT 0,
            total_messages INTEGER NOT NULL DEFAULT 0,
            avg_complexity REAL,
            top_topics TEXT, -- JSON array of top topics for the day
            hyperfocus_score REAL,
            task_completion_rate REAL,
            
            UNIQUE(date)
        )
        ''')
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversation_stats_date ON conversation_stats(date)")


def create_database(db_path: str) -> bool:
    """
    Create a new enhanced database.
    
    Args:
        db_path: Path where the database should be created
        
    Returns:
        True if successful, False otherwise
    """
    schema = DatabaseSchema(db_path)
    return schema.init_database()


def main():
    """Main function for demonstration and testing."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Initialize or upgrade ChatGPT Database Schema")
    parser.add_argument("--db", default="enhanced_chatgpt.db", 
                        help="Path to the database file (default: enhanced_chatgpt.db)")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")
    
    args = parser.parse_args()
    
    # Set up logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create schema and initialize database
    schema = DatabaseSchema(args.db, log_level=log_level)
    if schema.init_database():
        print(f"Database schema successfully created/upgraded at {args.db}")
    else:
        print(f"Error creating/upgrading database schema at {args.db}")


if __name__ == "__main__":
    main()
