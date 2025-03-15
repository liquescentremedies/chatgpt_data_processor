# Improving ChatGPT Data Processor Codebase...
Exported on 16/03/2025 at 01:59:53 [from Claude Chat](https://claude.ai/chat/1014a08e-db57-432b-b080-c3a2ba47aa9e) - with [SaveMyChatbot](https://save.hugocollin.com)

## User


##### Content:
---
**2025-03-15_23-10-41_Claude Chat_ChatGPT Conversation Analysis Toolkit...:**
```
# ChatGPT Conversation Analysis Toolkit...
Exported on 15/03/2025 at 23:10:41 [from Claude Chat](https://claude.ai/chat/15d17622-84f9-4947-b67c-3d96c281a966) - with [SaveMyChatbot](https://save.hugocollin.com)

## User


##### Content:
---
**repomix-output:**
```
This file is a merged representation of the entire codebase, combined into a single document by Repomix.

================================================================
File Summary
================================================================

Purpose:
--------
This file contains a packed representation of the entire repository's contents.
It is designed to be easily consumable by AI systems for analysis, code review,
or other automated processes.

File Format:
------------
The content is organized as follows:
1. This summary section
2. Repository information
3. Directory structure
4. Multiple file entries, each consisting of:
  a. A separator line (================)
  b. The file path (File: path/to/file)
  c. Another separator line
  d. The full contents of the file
  e. A blank line

Usage Guidelines:
-----------------
- This file should be treated as read-only. Any changes should be made to the
  original repository files, not this packed version.
- When processing this file, use the file path to distinguish
  between different files in the repository.
- Be aware that this file may contain sensitive information. Handle it with
  the same level of security as you would the original repository.

Notes:
------
- Some files may have been excluded based on .gitignore rules and Repomix's configuration
- Binary files are not included in this packed representation. Please refer to the Repository Structure section for a complete list of file paths, including binary files
- Files matching patterns in .gitignore are excluded
- Files matching default ignore patterns are excluded

Additional Info:
----------------

================================================================
Directory Structure
================================================================
core/
  database_schema.py
  json_parser.py
  metadata_extractor.py
  nlp_pipeline.py
explorer_html/
  index.html
templates/
  index.html
.gitignore
chatgpt_dashboard.py
chatgpt_data_analyzer.py
chatgpt_full_text_indexer.py
chatgpt_processor.py
chatgpt_summarizer.py
DEVELOPER_HANDOVER.md
import os.py
README_dashboard.md
README.md
requirements.txt
simple_chatgpt_explorer.py

================================================================
Files
================================================================

================
File: core/database_schema.py
================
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
            related_topics TEXT  -- JSON array of related topic IDs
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

================
File: core/json_parser.py
================
#!/usr/bin/env python3
"""
Unified JSON Parser for ChatGPT Data Processor

This module provides a robust parser for ChatGPT's complex nested JSON structure,
with enhanced metadata extraction focused on neurodivergent-specific markers.

It builds upon the parsing logic from both the main application and prototype notebooks
to create a more comprehensive solution.
"""

import json
import logging
import re
import os
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple, Union


class ChatGPTJSONParser:
    """Parser for ChatGPT conversation JSON data with enhanced metadata extraction."""

  def __init__(self, log_level=logging.INFO):
        """Initialize the parser with configurable logging."""
        self.logger = logging.getLogger("chatgpt_json_parser")
        self.logger.setLevel(log_level)
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def parse_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Parse a ChatGPT JSON file and return the structured conversations.
        
        Args:
            file_path: Path to the conversations.json file
            
        Returns:
            A list of parsed conversation dictionaries with enhanced metadata
        """
        self.logger.info(f"Parsing JSON file: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Process each conversation
            parsed_conversations = []
            for conversation in data:
                parsed_conversation = self.parse_conversation(conversation)
                if parsed_conversation:
                    parsed_conversations.append(parsed_conversation)
            
            self.logger.info(f"Successfully parsed {len(parsed_conversations)} conversations")
            return parsed_conversations
            
        except FileNotFoundError:
            self.logger.error(f"File not found: {file_path}")
            return []
        except json.JSONDecodeError:
            self.logger.error(f"Invalid JSON format in file: {file_path}")
            return []
        except Exception as e:
            self.logger.error(f"Unexpected error parsing file: {e}")
            return []
    
    def parse_conversation(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse a single conversation with enhanced metadata extraction.
        
        Args:
            conversation: Raw conversation dictionary from JSON
            
        Returns:
            Enhanced conversation dictionary with extracted metadata
        """
        try:
            conv_id = conversation.get('id', 'unknown')
            self.logger.debug(f"Parsing conversation: {conv_id}")
            
            # Extract basic metadata
            parsed = {
                'id': conv_id,
                'title': conversation.get('title', 'Untitled Conversation'),
                'create_time': conversation.get('create_time'),
                'update_time': conversation.get('update_time'),
                'mapping': conversation.get('mapping', {}),
                'current_node': conversation.get('current_node'),
                
                # Enhanced metadata
                'create_time_iso': self._timestamp_to_iso(conversation.get('create_time')),
                'update_time_iso': self._timestamp_to_iso(conversation.get('update_time')),
                'messages': [],
                'metadata': self._extract_enhanced_metadata(conversation)
            }
            
            # Extract messages in chronological order
            messages = self._extract_messages(conversation)
            parsed['messages'] = messages
            
            # Extract conversation text for full-text search
            parsed['full_text'] = self._create_full_text(messages)
            
            return parsed
            
        except Exception as e:
            self.logger.error(f"Error parsing conversation: {e}")
            return {}
    
    def _timestamp_to_iso(self, timestamp: Optional[float]) -> Optional[str]:
        """Convert Unix timestamp to ISO format datetime string."""
        if timestamp:
            try:
                return datetime.fromtimestamp(timestamp).isoformat()
            except (ValueError, TypeError):
                return None
        return None
    
    def _extract_messages(self, conversation: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract messages from conversation in chronological order.
        
        Args:
            conversation: Raw conversation dictionary
            
        Returns:
            List of message dictionaries with enhanced metadata
        """
        messages = []
        
        # Get the mapping and current node
        mapping = conversation.get('mapping', {})
        current_node = conversation.get('current_node')
        
        # Track processed nodes to avoid infinite loops
        processed_nodes = set()
        
        # Start from current node and walk backwards through parents
        nodes_in_reverse = []
        while current_node and current_node not in processed_nodes:
            processed_nodes.add(current_node)
            node = mapping.get(current_node, {})
            nodes_in_reverse.append((current_node, node))
            current_node = node.get('parent')
        
        # Process nodes in chronological order
        for node_id, node in reversed(nodes_in_reverse):
            message_data = node.get('message')
            if not message_data:
                continue
                
            # Process message content
            content = message_data.get('content', {})
            content_type = content.get('content_type', '')
            
            # Skip empty or non-text messages
            if content_type != 'text' or not content.get('parts'):
                continue
            
            # Skip system messages unless they're user-created
            author = message_data.get('author', {})
            author_role = author.get('role', '')
            is_user_system_message = message_data.get('metadata', {}).get('is_user_system_message', False)
            
            if author_role == 'system' and not is_user_system_message:
                continue
            
            # Extract message text
            message_text = self._get_message_content(message_data)
            if not message_text:
                continue
            
            # Build enhanced message object
            message = {
                'id': node_id,
                'role': author_role if author_role != 'assistant' else 'ChatGPT',
                'text': message_text,
                'create_time': message_data.get('create_time'),
                'create_time_iso': self._timestamp_to_iso(message_data.get('create_time')),
                'metadata': self._extract_message_metadata(message_data, message_text)
            }
            
            messages.append(message)
        
        return messages
    
    def _get_message_content(self, message: Dict[str, Any]) -> str:
        """
        Extract text content from a message.
        
        Args:
            message: Message dictionary
            
        Returns:
            Extracted text content
        """
        try:
            content = message.get('content', {})
            
            # Handle different content formats
            if isinstance(content, dict):
                if 'parts' in content and content['parts']:
                    return content['parts'][0]
                elif 'text' in content:
                    return content['text']
                elif 'result' in content:
                    return content['result']
                else:
                    # Unexpected structure - convert to string
                    return json.dumps(content, indent=2)
            elif isinstance(content, str):
                return content
            else:
                return str(content)
                
        except Exception as e:
            self.logger.warning(f"Error extracting message content: {e}")
            return ""
    
    def _create_full_text(self, messages: List[Dict[str, Any]]) -> str:
        """
        Create a full text representation of the conversation.
        
        Args:
            messages: List of parsed messages
            
        Returns:
            Full text of the conversation
        """
        text_parts = []
        
        for message in messages:
            role = message.get('role', 'unknown')
            content = message.get('text', '')
            
            text_parts.append(f"{role}\n{content}\n")
        
        return "\n".join(text_parts)
    
    def _extract_enhanced_metadata(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract enhanced metadata from the conversation focused on neurodivergent markers.
        
        Args:
            conversation: Raw conversation dictionary
            
        Returns:
            Dictionary of enhanced metadata
        """
        # Initialize with basic metadata
        metadata = {
            'word_count': 0,
            'message_count': 0,
            'user_message_count': 0,
            'chatgpt_message_count': 0,
            'conversation_duration': None,  # Will be calculated if timestamps available
            'model': self._extract_model_info(conversation),
            'topics': [],
            'sentiment_markers': {
                'emotional_language': [],
                'uncertainty_markers': 0,
                'certainty_markers': 0,
            },
            'cognitive_markers': {
                'question_count': 0,
                'list_count': 0,
                'code_block_count': 0,
                'hyperfocus_indicators': 0,
                'topic_shifts': 0,
                'executive_function_terms': 0,
            }
        }
        
        return metadata
    
    def _extract_message_metadata(self, message: Dict[str, Any], text: str) -> Dict[str, Any]:
        """
        Extract enhanced metadata from an individual message.
        
        Args:
            message: Raw message dictionary
            text: Extracted message text
            
        Returns:
            Dictionary of message-level metadata
        """
        # Count words
        words = re.findall(r'\b\w+\b', text.lower())
        word_count = len(words)
        
        # Count questions
        question_count = text.count('?')
        
        # Detect code blocks
        code_block_count = text.count('```')
        
        # Detect lists
        list_items = len(re.findall(r'^\s*[-*•]\s+', text, re.MULTILINE))
        numbered_list_items = len(re.findall(r'^\s*\d+\.\s+', text, re.MULTILINE))
        
        return {
            'word_count': word_count,
            'sentence_count': len(re.split(r'[.!?]+', text)),
            'question_count': question_count,
            'code_block_count': code_block_count // 2,  # Each block has opening and closing ```
            'list_count': list_items + numbered_list_items,
            'complexity': self._estimate_complexity(text),
        }
    
    def _extract_model_info(self, conversation: Dict[str, Any]) -> str:
        """Extract the model information from the conversation."""
        try:
            model_slug = conversation.get('model_slug', '')
            if model_slug:
                return model_slug
                
            # Try to extract from other metadata
            model = ''
            if 'gpt-4' in str(conversation):
                model = 'gpt-4'
            elif 'gpt-3.5' in str(conversation):
                model = 'gpt-3.5-turbo'
            
            return model
        except:
            return 'unknown'
    
    def _estimate_complexity(self, text: str) -> float:
        """
        Estimate cognitive complexity of text.
        
        A simple metric based on:
        - Average sentence length
        - Average word length
        - Presence of specialized terminology
        
        Returns:
            A complexity score between 0 and 5
        """
        # Get word and sentence counts
        words = re.findall(r'\b\w+\b', text.lower())
        sentences = re.split(r'[.!?]+', text)
        
        if not words or not sentences:
            return 0
        
        # Calculate average lengths
        avg_word_length = sum(len(word) for word in words) / len(words)
        avg_sentence_length = len(words) / len(sentences)
        
        # Define specialized terminology patterns
        specialized_terms = [
            r'\b[a-z]+tion\b',  # Words ending in 'tion'
            r'\b[a-z]+ism\b',    # Words ending in 'ism'
            r'\b[a-z]+ology\b',  # Words ending in 'ology'
            r'\b[a-z]+tomy\b',   # Words ending in 'tomy'
            r'\bneuro[a-z]+\b',  # Words starting with 'neuro'
            r'\bmeta[a-z]+\b',   # Words starting with 'meta'
        ]
        
        # Count specialized terms
        specialized_count = 0
        for pattern in specialized_terms:
            specialized_count += len(re.findall(pattern, text.lower()))
        
        # Calculate complexity score (0-5 scale)
        complexity = (
            (avg_word_length - 4) / 3 +  # Score from word length
            (avg_sentence_length - 10) / 15 +  # Score from sentence length
            specialized_count / 20  # Score from specialized terms
        )
        
        # Ensure score is between 0 and 5
        return max(0, min(5, complexity + 2))  # Baseline of 2
        
    def conversation_to_markdown(self, conversation: Dict[str, Any]) -> str:
        """
        Convert a parsed conversation to Markdown format.
        
        Args:
            conversation: A parsed conversation dictionary
            
        Returns:
            Markdown-formatted string representation
        """
        # Conversation metadata
        title = conversation.get('title', 'Untitled Conversation')
        create_date = conversation.get('create_time_iso', 'Unknown Date')
        if create_date:
            create_date = create_date.split('T')[0]
        
        # Create YAML frontmatter
        md = f"""---
title: {title}
date: {create_date}
model: {conversation.get('metadata', {}).get('model', 'unknown')}
tags:
- chatgpt
- conversation
---

# {title}

"""
        # Add messages
        for message in conversation.get('messages', []):
            role = message.get('role', 'unknown')
            text = message.get('text', '')
            
            md += f"## {role}\n\n{text}\n\n"
        
        return md
        
    def conversation_to_html(self, conversation: Dict[str, Any]) -> str:
        """
        Convert a parsed conversation to HTML format.
        
        Args:
            conversation: A parsed conversation dictionary
            
        Returns:
            HTML-formatted string representation
        """
        # Conversation metadata
        title = conversation.get('title', 'Untitled Conversation')
        create_date = conversation.get('create_time_iso', 'Unknown Date')
        
        # Create HTML
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; max-width: 800px; margin: 0 auto; padding: 20px; }}
        h1 {{ color: #333; }}
        .message {{ margin-bottom: 20px; padding: 10px; border-radius: 5px; }}
        .user {{ background-color: #f5f5f5; }}
        .chatgpt {{ background-color: #f0f7ff; }}
        .role {{ font-weight: bold; margin-bottom: 5px; }}
        .text {{ white-space: pre-wrap; }}
        .metadata {{ color: #666; font-size: 0.9em; }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    <div class="metadata">Created: {create_date}</div>
"""
        
        # Add messages
        for message in conversation.get('messages', []):
            role = message.get('role', 'unknown').lower()
            text = message.get('text', '')
            
            html += f"""
    <div class="message {role}">
        <div class="role">{role}</div>
        <div class="text">{text}</div>
    </div>
"""
        
        html += """
</body>
</html>
"""
        
        return html


def main():
    """Main function for demonstration and testing."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Process ChatGPT JSON data files")
    parser.add_argument("input_file", help="Path to the conversations.json file")
    parser.add_argument("--output", help="Output directory for processed files")
    parser.add_argument("--format", choices=["json", "markdown", "html"], default="json", 
                        help="Output format (default: json)")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")
    
    args = parser.parse_args()
    
    # Set up logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    parser = ChatGPTJSONParser(log_level=log_level)
    
    # Parse the input file
    conversations = parser.parse_file(args.input_file)
    
    # Create output directory if needed
    output_dir = args.output or "parsed_conversations"
    os.makedirs(output_dir, exist_ok=True)
    
    # Process each conversation
    for idx, conversation in enumerate(conversations):
        # Create a clean filename
        title = conversation.get('title', f'conversation_{idx}')
        clean_title = re.sub(r'[^\w\s-]', '', title).strip().replace(' ', '_')
        
        if args.format == "json":
            # Output as JSON
            output_file = os.path.join(output_dir, f"{clean_title}.json")
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(conversation, f, indent=2)
                
        elif args.format == "markdown":
            # Output as Markdown
            output_file = os.path.join(output_dir, f"{clean_title}.md")
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(parser.conversation_to_markdown(conversation))
                
        elif args.format == "html":
            # Output as HTML
            output_file = os.path.join(output_dir, f"{clean_title}.html")
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(parser.conversation_to_html(conversation))
    
    print(f"Processed {len(conversations)} conversations to {output_dir}")


if __name__ == "__main__":
    main()

================
File: core/metadata_extractor.py
================
#!/usr/bin/env python3
"""
Metadata Extractor for ChatGPT Data Processor

This module extracts enhanced metadata from ChatGPT conversations,
with a specific focus on neurodivergent-specific markers.
"""

import re
import logging
from typing import Dict, List, Any, Optional
import json


class MetadataExtractor:
    """Extracts enhanced metadata from ChatGPT conversations with a neurodivergent focus."""
    
    def __init__(self, log_level=logging.INFO):
        """Initialize the metadata extractor."""
        self.logger = logging.getLogger("metadata_extractor")
        self.logger.setLevel(log_level)
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def extract_metadata(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract enhanced metadata from a conversation.
        
        Args:
            conversation: Parsed conversation data
            
        Returns:
            Dictionary with enhanced metadata
        """
        metadata = {
            'message_stats': self._extract_message_stats(conversation),
            'cognitive_markers': self._extract_cognitive_markers(conversation),
            'emotional_markers': self._extract_emotional_markers(conversation),
            'executive_function': self._extract_executive_function(conversation),
            'model_info': self._extract_model_info(conversation)
        }
        
        return metadata
    
    def _extract_message_stats(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """Extract basic message statistics."""
        messages = conversation.get('messages', [])
        
        stats = {
            'total_messages': len(messages),
            'user_messages': 0,
            'assistant_messages': 0,
            'avg_user_length': 0,
            'avg_assistant_length': 0,
            'user_word_count': 0,
            'assistant_word_count': 0
        }
        
        user_lengths = []
        assistant_lengths = []
        user_words = 0
        assistant_words = 0
        
        for msg in messages:
            role = msg.get('role', '').lower()
            text = msg.get('text', '')
            
            # Count words
            word_count = len(re.findall(r'\b\w+\b', text))
            
            if role == 'user':
                stats['user_messages'] += 1
                user_lengths.append(len(text))
                user_words += word_count
            elif role in ['assistant', 'chatgpt']:
                stats['assistant_messages'] += 1
                assistant_lengths.append(len(text))
                assistant_words += word_count
        
        # Calculate averages
        if user_lengths:
            stats['avg_user_length'] = sum(user_lengths) / len(user_lengths)
            stats['user_word_count'] = user_words
        
        if assistant_lengths:
            stats['avg_assistant_length'] = sum(assistant_lengths) / len(assistant_lengths)
            stats['assistant_word_count'] = assistant_words
        
        return stats
    
    def _extract_cognitive_markers(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """Extract markers related to cognitive patterns."""
        messages = conversation.get('messages', [])
        
        markers = {
            'hyperfocus_indicators': 0,
            'topic_shifts': 0,
            'complexity_markers': 0,
            'detailed_explanations': 0,
            'question_density': 0
        }
        
        # Extract all user messages
        user_messages = [msg.get('text', '') for msg in messages if msg.get('role', '').lower() == 'user']
        
        # Check for hyperfocus (long, detailed messages)
        long_messages = sum(1 for text in user_messages if len(text) > 300)
        markers['hyperfocus_indicators'] = long_messages
        
        # Check for detailed explanations
        detail_markers = ['detailed', 'specifically', 'precisely', 'exactly', 'step by step', 'comprehensive']
        detail_count = sum(1 for text in user_messages if any(marker in text.lower() for marker in detail_markers))
        markers['detailed_explanations'] = detail_count
        
        # Count question marks as indicators of question density
        question_marks = sum(text.count('?') for text in user_messages)
        markers['question_density'] = question_marks / len(user_messages) if user_messages else 0
        
        # Check for topic shifts
        previous_topic = None
        topic_shifts = 0
        
        for text in user_messages:
            # Extract first sentence as a simple topic indicator
            sentences = text.split('.')
            if sentences:
                current_topic = sentences[0][:50]
                
                # Check if topic appears to have shifted
                if previous_topic and not self._text_similarity(previous_topic, current_topic):
                    topic_shifts += 1
                
                previous_topic = current_topic
        
        markers['topic_shifts'] = topic_shifts
        
        # Check for complexity markers (long words, specialized terminology)
        complexity_indicators = [
            r'\b\w{10,}\b',  # Long words (10+ characters)
            r'\b[a-z]+ology\b',  # Words ending in 'ology'
            r'\b[a-z]+ational\b',  # Words ending in 'ational'
            r'\b[a-z]+istic\b',  # Words ending in 'istic'
            r'\b[a-z]+ization\b',  # Words ending in 'ization'
            r'\bmeta[a-z]+\b',  # Words starting with 'meta'
            r'\binter[a-z]+\b',  # Words starting with 'inter'
        ]
        
        complexity_count = 0
        for pattern in complexity_indicators:
            for text in user_messages:
                complexity_count += len(re.findall(pattern, text.lower()))
        
        markers['complexity_markers'] = complexity_count
        
        return markers
    
    def _extract_emotional_markers(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """Extract markers related to emotional states."""
        messages = conversation.get('messages', [])
        
        markers = {
            'positive_emotion': 0,
            'negative_emotion': 0,
            'uncertainty': 0,
            'frustration': 0,
            'emotional_words': []
        }
        
        # Extract all user messages
        user_messages = [msg.get('text', '') for msg in messages if msg.get('role', '').lower() == 'user']
        full_text = ' '.join(user_messages)
        
        # Define emotion word dictionaries
        positive_words = [
            'happy', 'glad', 'excited', 'pleased', 'joy', 'love', 'like', 'enjoy', 
            'excellent', 'wonderful', 'amazing', 'fantastic', 'great', 'good', 'positive'
        ]
        
        negative_words = [
            'sad', 'upset', 'unhappy', 'disappointed', 'depressed', 'anxious', 'worried',
            'fear', 'hate', 'dislike', 'angry', 'frustrating', 'terrible', 'horrible'
        ]
        
        uncertainty_words = [
            'maybe', 'perhaps', 'possibly', 'uncertain', 'unsure', 'not sure', 'unclear',
            'confused', 'confusing', 'doubt', 'wonder', 'wondering', 'not certain'
        ]
        
        frustration_words = [
            'frustrated', 'frustrating', 'annoying', 'annoyed', 'difficult', 'challenging',
            'struggle', 'struggling', 'stuck', 'problem', 'issue', 'can\'t', 'cannot', 'hard'
        ]
        
        # Count emotional words
        found_emotional_words = []
        
        for word in positive_words:
            count = len(re.findall(r'\b' + word + r'\b', full_text.lower()))
            markers['positive_emotion'] += count
            if count > 0:
                found_emotional_words.append({'word': word, 'count': count, 'type': 'positive'})
        
        for word in negative_words:
            count = len(re.findall(r'\b' + word + r'\b', full_text.lower()))
            markers['negative_emotion'] += count
            if count > 0:
                found_emotional_words.append({'word': word, 'count': count, 'type': 'negative'})
        
        for word in uncertainty_words:
            count = len(re.findall(r'\b' + word + r'\b', full_text.lower()))
            markers['uncertainty'] += count
            if count > 0:
                found_emotional_words.append({'word': word, 'count': count, 'type': 'uncertainty'})
        
        for word in frustration_words:
            count = len(re.findall(r'\b' + word + r'\b', full_text.lower()))
            markers['frustration'] += count
            if count > 0:
                found_emotional_words.append({'word': word, 'count': count, 'type': 'frustration'})
        
        # Sort by count and keep top 10
        markers['emotional_words'] = sorted(found_emotional_words, key=lambda x: x['count'], reverse=True)[:10]
        
        return markers
    
    def _extract_executive_function(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """Extract markers related to executive function."""
        messages = conversation.get('messages', [])
        
        markers = {
            'task_related': 0,
            'planning_related': 0,
            'organization_related': 0,
            'time_management': 0,
            'potential_tasks': []
        }
        
        # Extract all user messages
        user_messages = [msg.get('text', '') for msg in messages if msg.get('role', '').lower() == 'user']
        full_text = ' '.join(user_messages)
        
        # Task-related patterns
        task_patterns = [
            r'\bneed to\b.*?\b(do|complete|finish|start|begin)\b',
            r'\bshould\b.*?\b(do|complete|finish|start|begin)\b',
            r'\bhave to\b.*?\b(do|complete|finish|start|begin)\b',
            r'\btask[s]?\b',
            r'\bto-do\b',
            r'\bremind (me|you) to\b'
        ]
        
        for pattern in task_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            markers['task_related'] += len(matches)
        
        # Planning-related patterns
        planning_patterns = [
            r'\bplan[s]?\b', r'\bschedule[s]?\b', r'\bstrategy\b', r'\bstep[s]?\b',
            r'\bprocedure[s]?\b', r'\bmethod[s]?\b', r'\bapproach\b', r'\bsystem\b'
        ]
        
        for pattern in planning_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            markers['planning_related'] += len(matches)
        
        # Organization-related patterns
        org_patterns = [
            r'\borg[a]?ni[z|s]e\b', r'\bstructure\b', r'\barrang[e]?\b', r'\border\b',
            r'\bcategori[z|s]e\b', r'\bsort\b', r'\bgroup\b', r'\bclassify\b'
        ]
        
        for pattern in org_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            markers['organization_related'] += len(matches)
        
        # Time management patterns
        time_patterns = [
            r'\btime\b', r'\bschedule\b', r'\bdeadline\b', r'\bdue\b', r'\bdate\b',
            r'\bday[s]?\b', r'\bweek[s]?\b', r'\bmonth[s]?\b', r'\byear[s]?\b',
            r'\bhour[s]?\b', r'\bminute[s]?\b', r'\bsecond[s]?\b'
        ]
        
        for pattern in time_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            markers['time_management'] += len(matches)
        
        # Extract potential tasks
        task_sentences = []
        sentences = re.split(r'[.!?]+', full_text)
        
        for sentence in sentences:
            if any(re.search(pattern, sentence, re.IGNORECASE) for pattern in task_patterns):
                # Clean up the sentence
                clean_sentence = sentence.strip()
                if clean_sentence:
                    task_sentences.append(clean_sentence)
        
        markers['potential_tasks'] = task_sentences[:5]  # Limit to top 5 tasks
        
        return markers
    
    def _extract_model_info(self, conversation: Dict[str, Any]) -> str:
        """Extract the model information from the conversation."""
        try:
            model_slug = conversation.get('model_slug', '')
            if model_slug:
                return model_slug
                
            # Try to extract from other metadata
            model = ''
            if 'gpt-4' in str(conversation):
                model = 'gpt-4'
            elif 'gpt-3.5' in str(conversation):
                model = 'gpt-3.5-turbo'
            
            return model
        except:
            return 'unknown'
    
    def _text_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate a simple similarity score between two text snippets.
        
        Args:
            text1: First text snippet
            text2: Second text snippet
            
        Returns:
            Similarity score between 0 and 1
        """
        # Convert to lowercase and tokenize
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        # Remove very common words
        common_words = {'the', 'a', 'an', 'in', 'on', 'at', 'to', 'for', 'with', 'by'}
        words1 = words1 - common_words
        words2 = words2 - common_words
        
        # Calculate Jaccard similarity
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        return intersection / union if union > 0 else 0.0


def extract_metadata(conversation: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convenience function to extract metadata from a single conversation.
    
    Args:
        conversation: Parsed conversation data
        
    Returns:
        Dictionary with extracted metadata
    """
    extractor = MetadataExtractor()
    return extractor.extract_metadata(conversation)


def main():
    """Main function for demonstration and testing."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Extract metadata from ChatGPT conversations")
    parser.add_argument("input_file", help="Path to a JSON file with parsed conversation data")
    parser.add_argument("--output", help="Output file for metadata (defaults to stdout)")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")
    
    args = parser.parse_args()
    
    # Set up logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Load conversation data
    try:
        with open(args.input_file, 'r', encoding='utf-8') as f:
            conversation = json.load(f)
    except Exception as e:
        print(f"Error loading conversation data: {e}")
        return 1
    
    # Extract metadata
    extractor = MetadataExtractor(log_level=log_level)
    metadata = extractor.extract_metadata(conversation)
    
    # Output metadata
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)
        print(f"Metadata saved to: {args.output}")
    else:
        print(json.dumps(metadata, indent=2))
    
    return 0


if __name__ == "__main__":
    main()

================
File: core/nlp_pipeline.py
================
#!/usr/bin/env python3
"""
Simplified NLP Pipeline for ChatGPT Data Processor

This module provides basic NLP capabilities for analyzing ChatGPT conversations,
focusing on features relevant to neurodivergent users.

Key functions:
- Topic extraction
- Sentiment analysis
- Cognitive pattern detection
- Interest tracking
"""

import re
import logging
from typing import List, Dict, Any, Optional
import json
from collections import Counter
import sqlite3

# Optional imports - will be used if available
try:
    import nltk
    from nltk.tokenize import sent_tokenize, word_tokenize
    from nltk.corpus import stopwords
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.cluster import DBSCAN
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False


class SimplifiedNLPPipeline:
    """A lightweight NLP pipeline for ChatGPT conversation analysis."""
    
    def __init__(self, db_path: Optional[str] = None, log_level=logging.INFO):
        """Initialize the NLP pipeline."""
        self.db_path = db_path
        self.logger = logging.getLogger("nlp_pipeline")
        self.logger.setLevel(log_level)
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        
        # Initialize NLTK resources if available
        if NLTK_AVAILABLE:
            try:
                nltk.data.find('tokenizers/punkt')
            except LookupError:
                self.logger.warning("NLTK punkt tokenizer not found. Some features may be limited.")
            
            try:
                nltk.data.find('corpora/stopwords')
            except LookupError:
                self.logger.warning("NLTK stopwords not found. Some features may be limited.")
    
    def analyze_conversation(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a conversation and extract insights.
        
        Args:
            conversation: Parsed conversation data
            
        Returns:
            Dictionary with analysis results
        """
        results = {
            'id': conversation.get('id', 'unknown'),
            'title': conversation.get('title', 'Untitled'),
            'messages_count': len(conversation.get('messages', [])),
            'topics': [],
            'sentiment': {},
            'cognitive_patterns': [],
            'special_interests': [],
            'exec_function_markers': {}
        }
        
        # Extract full text for analysis
        full_text = conversation.get('full_text', '')
        if not full_text and 'messages' in conversation:
            full_text = ' '.join([msg.get('text', '') for msg in conversation['messages']])
        
        if not full_text:
            self.logger.warning(f"No text content found in conversation {results['id']}")
            return results
        
        # Extract topics
        results['topics'] = self.extract_topics(full_text)
        
        # Basic sentiment analysis
        results['sentiment'] = self.analyze_sentiment(full_text)
        
        # Find cognitive patterns
        results['cognitive_patterns'] = self.detect_cognitive_patterns(full_text, conversation.get('messages', []))
        
        # Identify potential special interests
        results['special_interests'] = self.identify_special_interests(conversation.get('messages', []))
        
        # Find executive function markers
        results['exec_function_markers'] = self.detect_executive_function_markers(full_text)
        
        return results
    
    def extract_topics(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract main topics from text.
        
        Args:
            text: Text to analyze
            
        Returns:
            List of topic dictionaries with name and relevance
        """
        topics = []
        
        if NLTK_AVAILABLE and SKLEARN_AVAILABLE:
            # Use TF-IDF for more advanced topic extraction
            try:
                stop_words = set(stopwords.words('english'))
                tfidf = TfidfVectorizer(max_features=100, stop_words=stop_words)
                
                # Split text into sentences
                sentences = sent_tokenize(text)
                if not sentences:
                    return topics
                
                # Calculate TF-IDF
                tfidf_matrix = tfidf.fit_transform(sentences)
                feature_names = tfidf.get_feature_names_out()
                
                # Extract top terms
                dense = tfidf_matrix.todense()
                if NUMPY_AVAILABLE:
                    dense_arr = np.array(dense)
                    sums = dense_arr.sum(axis=0)
                    top_indices = sums.argsort()[0, -10:]
                    top_terms = [feature_names[i] for i in top_indices[0]]
                    
                    for term in top_terms:
                        if len(term) > 3:  # Filter out very short terms
                            topics.append({
                                'name': term,
                                'relevance': float(sums[0, top_indices[top_terms.index(term)]])
                            })
            except Exception as e:
                self.logger.warning(f"Advanced topic extraction failed: {e}")
        
        # Fallback to simple keyword extraction
        if not topics:
            # Clean and tokenize text
            clean_text = re.sub(r'[^\w\s]', '', text.lower())
            words = clean_text.split()
            
            # Remove common words
            common_words = {'the', 'a', 'an', 'in', 'on', 'at', 'to', 'for', 'with', 'by', 
                           'about', 'like', 'through', 'over', 'before', 'between', 'after',
                           'since', 'without', 'under', 'within', 'along', 'following',
                           'across', 'behind', 'beyond', 'plus', 'except', 'but', 'up',
                           'out', 'around', 'down', 'off', 'above', 'near', 'and', 'or',
                           'but', 'so', 'because', 'if', 'when', 'where', 'how', 'what',
                           'who', 'whom', 'this', 'that', 'these', 'those', 'is', 'are',
                           'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
                           'do', 'does', 'did', 'can', 'could', 'will', 'would', 'shall',
                           'should', 'may', 'might', 'must', 'user', 'chatgpt', 'i', 'you',
                           'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'}
            
            filtered_words = [word for word in words if word not in common_words and len(word) > 3]
            
            # Count word frequencies
            word_counts = Counter(filtered_words)
            
            # Extract top words as topics
            for word, count in word_counts.most_common(5):
                topics.append({
                    'name': word,
                    'relevance': count / len(filtered_words) if filtered_words else 0
                })
        
        return topics
    
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Perform basic sentiment analysis.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with sentiment metrics
        """
        # Define simple emotion lexicons
        positive_words = {'good', 'great', 'excellent', 'wonderful', 'amazing', 'fantastic',
                         'happy', 'glad', 'positive', 'love', 'like', 'enjoy', 'excited',
                         'impressive', 'beneficial', 'helpful', 'success', 'successful',
                         'beautiful', 'best', 'better', 'wonderful', 'pleased', 'thank',
                         'thanks', 'appreciated', 'well', 'perfect', 'clear', 'clearly'}
        
        negative_words = {'bad', 'terrible', 'awful', 'horrible', 'poor', 'negative',
                         'sad', 'unhappy', 'hate', 'dislike', 'difficult', 'struggle',
                         'problem', 'issue', 'trouble', 'fail', 'failure', 'wrong',
                         'error', 'mistake', 'concern', 'concerned', 'sorry', 'unfortunate',
                         'unfortunately', 'confusing', 'confused', 'frustrating', 'frustrated'}
        
        uncertainty_words = {'maybe', 'perhaps', 'possibly', 'probably', 'might', 'may',
                           'could', 'uncertain', 'unclear', 'unknown', 'wonder', 'question',
                           'doubtful', 'doubt', 'unsure', 'guess', 'guessing', 'sometimes',
                           'somewhat', 'somehow', 'not sure', 'not certain', 'confused'}
        
        certainty_words = {'certainly', 'definitely', 'absolutely', 'surely', 'clearly',
                          'obviously', 'undoubtedly', 'unquestionably', 'indeed', 'always',
                          'never', 'must', 'will', 'certain', 'sure', 'positive', 'confident',
                          'know', 'known', 'proven', 'fact', 'factual', 'guaranteed'}
        
        # Clean and tokenize text
        clean_text = re.sub(r'[^\w\s]', '', text.lower())
        words = clean_text.split()
        
        # Count sentiment words
        pos_count = sum(1 for word in words if word in positive_words)
        neg_count = sum(1 for word in words if word in negative_words)
        uncertainty_count = sum(1 for word in words if word in uncertainty_words)
        certainty_count = sum(1 for word in words if word in certainty_words)
        
        # Calculate sentiment scores
        total_words = len(words) if words else 1  # Avoid division by zero
        
        return {
            'positive_score': pos_count / total_words,
            'negative_score': neg_count / total_words,
            'uncertainty_score': uncertainty_count / total_words,
            'certainty_score': certainty_count / total_words,
            'overall_sentiment': (pos_count - neg_count) / total_words,
            'emotional_intensity': (pos_count + neg_count) / total_words
        }
    
    def detect_cognitive_patterns(self, text: str, messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect patterns that may indicate different cognitive states.
        
        Args:
            text: Full conversation text
            messages: List of message dictionaries
            
        Returns:
            List of detected cognitive patterns
        """
        patterns = []
        
        # Check for hyperfocus indicators
        if messages:
            # Find messages with high complexity or detail
            detailed_messages = []
            for msg in messages:
                if msg.get('role') == 'user':
                    msg_text = msg.get('text', '')
                    
                    # Check message length (longer messages may indicate hyperfocus)
                    if len(msg_text) > 300:
                        # Check for detailed explanations
                        if re.search(r'(step[- ]by[- ]step|detailed|specific|exactly how|precisely)', msg_text, re.IGNORECASE):
                            detailed_messages.append(msg)
            
            if len(detailed_messages) >= 2:
                patterns.append({
                    'type': 'hyperfocus',
                    'indicators': len(detailed_messages),
                    'confidence': 0.7 if len(detailed_messages) > 3 else 0.5
                })
        
        # Check for context switching
        topic_shifts = 0
        previous_topic = None
        
        for msg in messages:
            if msg.get('role') == 'user':
                msg_text = msg.get('text', '')
                # Extract simple topic by looking at first sentence
                sentences = msg_text.split('.')
                if sentences:
                    current_topic = sentences[0][:50]
                    
                    # Check if this appears to be a topic shift
                    if previous_topic and not self._text_similarity(previous_topic, current_topic):
                        topic_shifts += 1
                    
                    previous_topic = current_topic
        
        if topic_shifts > 1:
            patterns.append({
                'type': 'topic_shifting',
                'indicators': topic_shifts,
                'confidence': min(0.5 + (topic_shifts / 10), 0.9)
            })
        
        # Check for perfectionism indicators
        perfectionism_markers = re.findall(r'(perfect|exact|precise|correct|right way|best practice|optimal|ideal|flawless)', text, re.IGNORECASE)
        if len(perfectionism_markers) > 3:
            patterns.append({
                'type': 'perfectionism',
                'indicators': len(perfectionism_markers),
                'confidence': min(0.4 + (len(perfectionism_markers) / 20), 0.8)
            })
        
        return patterns
    
    def identify_special_interests(self, messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Identify potential special interests based on message patterns.
        
        Args:
            messages: List of message dictionaries
            
        Returns:
            List of potential special interests
        """
        if not messages:
            return []
        
        # Extract all user messages
        user_texts = [msg.get('text', '') for msg in messages if msg.get('role') == 'user']
        if not user_texts:
            return []
        
        # Combine all user text
        combined_text = ' '.join(user_texts)
        
        # Extract topics using the extract_topics method
        all_topics = self.extract_topics(combined_text)
        
        # Filter to find recurring topics that may indicate special interests
        special_interests = []
        
        for topic in all_topics:
            # Count occurrences in individual messages
            topic_name = topic['name']
            occurrences = sum(1 for text in user_texts if topic_name in text.lower())
            
            # If a topic appears in multiple messages, it might be a special interest
            if occurrences >= 2:
                special_interests.append({
                    'name': topic_name,
                    'occurrences': occurrences,
                    'relevance': topic['relevance'],
                    'confidence': min(0.3 + (occurrences / 10), 0.9)
                })
        
        return sorted(special_interests, key=lambda x: x['occurrences'], reverse=True)[:3]
    
    def detect_executive_function_markers(self, text: str) -> Dict[str, Any]:
        """
        Detect markers related to executive function.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with executive function markers
        """
        # Initialize results
        results = {
            'task_markers': 0,
            'planning_markers': 0,
            'organization_markers': 0,
            'time_management_markers': 0,
            'working_memory_markers': 0,
            'potential_tasks': []
        }
        
        # Look for task-related markers
        task_patterns = [
            r'\bneed to\b.*?\b(do|complete|finish|start|begin)\b',
            r'\bshould\b.*?\b(do|complete|finish|start|begin)\b',
            r'\bhave to\b.*?\b(do|complete|finish|start|begin)\b',
            r'\btask[s]?\b',
            r'\bto-do\b',
            r'\bremind (me|you) to\b'
        ]
        
        for pattern in task_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            results['task_markers'] += len(matches)
        
        # Extract potential tasks
        task_sentences = []
        sentences = re.split(r'[.!?]+', text)
        
        for sentence in sentences:
            if any(re.search(pattern, sentence, re.IGNORECASE) for pattern in task_patterns):
                # Clean up the sentence
                clean_sentence = sentence.strip()
                if clean_sentence:
                    task_sentences.append(clean_sentence)
        
        results['potential_tasks'] = task_sentences[:5]  # Limit to top 5 tasks
        
        # Check for planning markers
        planning_patterns = [
            r'\bplan[s]?\b', r'\bschedule[s]?\b', r'\bstrategy\b', r'\bstep[s]?\b',
            r'\bprocedure[s]?\b', r'\bmethod[s]?\b', r'\bapproach\b', r'\bsystem\b'
        ]
        
        for pattern in planning_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            results['planning_markers'] += len(matches)
        
        # Check for organization markers
        org_patterns = [
            r'\borg[a]?ni[z|s]e\b', r'\bstructure\b', r'\barrang[e]?\b', r'\border\b',
            r'\bcategori[z|s]e\b', r'\bsort\b', r'\bgroup\b', r'\bclassify\b'
        ]
        
        for pattern in org_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            results['organization_markers'] += len(matches)
        
        # Check for time management markers
        time_patterns = [
            r'\btime\b', r'\bschedule\b', r'\bdeadline\b', r'\bdue\b', r'\bdate\b',
            r'\bday[s]?\b', r'\bweek[s]?\b', r'\bmonth[s]?\b', r'\byear[s]?\b',
            r'\bhour[s]?\b', r'\bminute[s]?\b', r'\bsecond[s]?\b'
        ]
        
        for pattern in time_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            results['time_management_markers'] += len(matches)
        
        # Check for working memory markers
        memory_patterns = [
            r'\bremember\b', r'\bforget\b', r'\bmemory\b', r'\brecall\b', r'\bremind\b',
            r'\bkeep in mind\b', r'\bdon\'t forget\b', r'\bmake sure\b'
        ]
        
        for pattern in memory_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            results['working_memory_markers'] += len(matches)
        
        return results
    
    def _text_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate a simple similarity score between two text snippets.
        
        Args:
            text1: First text snippet
            text2: Second text snippet
            
        Returns:
            Similarity score between 0 and 1
        """
        # Convert to lowercase and tokenize
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        # Remove very common words
        common_words = {'the', 'a', 'an', 'in', 'on', 'at', 'to', 'for', 'with', 'by'}
        words1 = words1 - common_words
        words2 = words2 - common_words
        
        # Calculate Jaccard similarity
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        return intersection / union if union > 0 else 0.0
    
    def save_to_database(self, conversation_id: int, analysis_results: Dict[str, Any]) -> bool:
        """
        Save analysis results to the database.
        
        Args:
            conversation_id: ID of the conversation in the database
            analysis_results: Analysis results to save
            
        Returns:
            True if successful, False otherwise
        """
        if not self.db_path:
            self.logger.warning("No database path specified, skipping save.")
            return False
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Update conversation with analysis results
            cursor.execute("""
                UPDATE conversations SET 
                    last_analyzed = CURRENT_TIMESTAMP,
                    word_count = ?,
                    message_count = ?,
                    avg_complexity = ?,
                    question_count = ?,
                    hyperfocus_indicators = ?,
                    topic_shifts = ?,
                    emotional_intensity = ?
                WHERE id = ?
            """, (
                analysis_results.get('word_count', 0),
                analysis_results.get('messages_count', 0),
                analysis_results.get('avg_complexity', 0),
                analysis_results.get('question_count', 0),
                next((p['indicators'] for p in analysis_results.get('cognitive_patterns', []) 
                     if p['type'] == 'hyperfocus'), 0),
                next((p['indicators'] for p in analysis_results.get('cognitive_patterns', []) 
                     if p['type'] == 'topic_shifting'), 0),
                analysis_results.get('sentiment', {}).get('emotional_intensity', 0),
                conversation_id
            ))
            
            # Save topics
            for topic in analysis_results.get('topics', []):
                # Check if topic exists
                cursor.execute("SELECT id FROM topics WHERE name = ?", (topic['name'],))
                result = cursor.fetchone()
                
                if result:
                    topic_id = result[0]
                    # Update topic
                    cursor.execute("""
                        UPDATE topics SET 
                            occurrence_count = occurrence_count + 1,
                            last_appearance = CURRENT_TIMESTAMP
                        WHERE id = ?
                    """, (topic_id,))
                else:
                    # Insert new topic
                    cursor.execute("""
                        INSERT INTO topics (name, first_appearance, last_appearance, occurrence_count)
                        VALUES (?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, 1)
                    """, (topic['name'],))
                    topic_id = cursor.lastrowid
                
                # Link topic to conversation
                cursor.execute("""
                    INSERT OR REPLACE INTO conversation_topics 
                    (conversation_id, topic_id, relevance_score)
                    VALUES (?, ?, ?)
                """, (conversation_id, topic_id, topic.get('relevance', 0.5)))
            
            # Save special interests
            for interest in analysis_results.get('special_interests', []):
                # Check if topic exists
                cursor.execute("SELECT id FROM topics WHERE name = ?", (interest['name'],))
                result = cursor.fetchone()
                
                if result:
                    topic_id = result[0]
                    # Update as special interest
                    cursor.execute("""
                        UPDATE topics SET 
                            is_special_interest = 1,
                            occurrence_count = occurrence_count + ?,
                            last_appearance = CURRENT_TIMESTAMP
                        WHERE id = ?
                    """, (interest.get('occurrences', 1), topic_id))
                else:
                    # Insert new special interest
                    cursor.execute("""
                        INSERT INTO topics 
                        (name, is_special_interest, first_appearance, last_appearance, occurrence_count)
                        VALUES (?, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, ?)
                    """, (interest['name'], interest.get('occurrences', 1)))
            
            # Save potential tasks
            for task_text in analysis_results.get('exec_function_markers', {}).get('potential_tasks', []):
                cursor.execute("""
                    INSERT INTO tasks (conversation_id, task_text, extracted_at)
                    VALUES (?, ?, CURRENT_TIMESTAMP)
                """, (conversation_id, task_text))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving analysis results to database: {e}")
            if conn:
                conn.rollback()
                conn.close()
            return False


def analyze_conversation(conversation: Dict[str, Any], db_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Convenience function to analyze a single conversation.
    
    Args:
        conversation: Parsed conversation data
        db_path: Optional path to database for saving results
        
    Returns:
        Dictionary with analysis results
    """
    pipeline = SimplifiedNLPPipeline(db_path)
    return pipeline.analyze_conversation(conversation)


def main():
    """Main function for demonstration and testing."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Analyze ChatGPT conversations with NLP")
    parser.add_argument("input_file", help="Path to a JSON file with parsed conversation data")
    parser.add_argument("--db", help="Path to the database file for saving results")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")
    
    args = parser.parse_args()
    
    # Set up logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Load conversation data
    try:
        with open(args.input_file, 'r', encoding='utf-8') as f:
            conversation = json.load(f)
    except Exception as e:
        print(f"Error loading conversation data: {e}")
        return 1
    
    # Create pipeline and analyze conversation
    pipeline = SimplifiedNLPPipeline(args.db, log_level=log_level)
    results = pipeline.analyze_conversation(conversation)
    
    # Print results
    print(json.dumps(results, indent=2))
    
    # Save to database if specified
    if args.db and 'id' in conversation:
        if pipeline.save_to_database(conversation['id'], results):
            print(f"Analysis results saved to database: {args.db}")
        else:
            print(f"Failed to save analysis results to database")
    
    return 0


if __name__ == "__main__":
    main()

================
File: explorer_html/index.html
================
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ChatGPT Database Explorer</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            max-width: 1200px;
            margin: 0 auto;
        }
        .container {
            display: flex;
            flex-direction: column;
            min-height: 100vh;
        }
        header {
            background-color: #f5f5f5;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 20px;
            text-align: center;
        }
        h1 {
            margin: 0;
            color: #333;
        }
        .search-container {
            margin-bottom: 20px;
        }
        .search-box {
            width: 70%;
            padding: 10px;
            font-size: 16px;
            border: 1px solid #ddd;
            border-radius: 4px;
        }
        .search-button {
            padding: 10px 20px;
            background-color: #4CAF50;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
        }
        .search-button:hover {
            background-color: #45a049;
        }
        .main-content {
            display: flex;
            flex: 1;
        }
        .results-panel {
            flex: 1;
            margin-right: 20px;
            overflow-y: auto;
            max-height: 70vh;
        }
        .detail-panel {
            flex: 2;
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 20px;
            overflow-y: auto;
            max-height: 70vh;
            white-space: pre-wrap;
        }
        .result-item {
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 10px;
            margin-bottom: 10px;
            cursor: pointer;
            transition: background-color 0.2s;
        }
        .result-item:hover {
            background-color: #f9f9f9;
        }
        .result-title {
            font-weight: bold;
            margin-bottom: 5px;
        }
        .result-preview {
            color: #666;
            overflow: hidden;
            text-overflow: ellipsis;
            display: -webkit-box;
            -webkit-line-clamp: 3;
            -webkit-box-orient: vertical;
        }
        .highlight {
            background-color: yellow;
            font-weight: bold;
        }
        .detail-title {
            font-size: 1.5em;
            margin-bottom: 10px;
            padding-bottom: 10px;
            border-bottom: 1px solid #ddd;
        }
        .detail-content {
            padding: 10px 0;
        }
        .loading {
            text-align: center;
            padding: 20px;
            font-style: italic;
            color: #666;
        }
        footer {
            margin-top: 20px;
            text-align: center;
            color: #666;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>ChatGPT Database Explorer</h1>
            <p>Search and explore your ChatGPT conversations</p>
        </header>
        
        <div class="search-container">
            <input type="text" id="searchBox" class="search-box" placeholder="Enter search term...">
            <button id="searchButton" class="search-button">Search</button>
        </div>
        
        <div class="main-content">
            <div class="results-panel" id="resultsPanel">
                <p>Enter a search term above to find conversations.</p>
            </div>
            
            <div class="detail-panel" id="detailPanel">
                <div class="detail-title" id="detailTitle">No conversation selected</div>
                <div class="detail-content" id="detailContent">
                    Select a conversation from the search results to view its contents.
                </div>
            </div>
        </div>
        
        <footer>
            <p>Simple ChatGPT Database Explorer | Generated on 2025-03-11 06:07:58</p>
        </footer>
    </div>
    
    <script>
        document.getElementById('searchButton').addEventListener('click', performSearch);
        document.getElementById('searchBox').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                performSearch();
            }
        });
        
        function performSearch() {
            const searchTerm = document.getElementById('searchBox').value.trim();
            if (!searchTerm) return;
            
            const resultsPanel = document.getElementById('resultsPanel');
            resultsPanel.innerHTML = '<div class="loading">Searching...</div>';
            
            fetch(`/search?q=${encodeURIComponent(searchTerm)}`)
                .then(response => response.json())
                .then(data => {
                    displayResults(data.results, searchTerm);
                })
                .catch(error => {
                    resultsPanel.innerHTML = `<p>Error performing search: ${error}</p>`;
                });
        }
        
        function displayResults(results, searchTerm) {
            const resultsPanel = document.getElementById('resultsPanel');
            resultsPanel.innerHTML = '';
            
            if (results.length === 0) {
                resultsPanel.innerHTML = '<p>No results found.</p>';
                return;
            }
            
            for (const result of results) {
                const resultItem = document.createElement('div');
                resultItem.className = 'result-item';
                resultItem.innerHTML = `
                    <div class="result-title">${highlightText(result.title, searchTerm)}</div>
                    <div class="result-preview">${highlightText(result.preview, searchTerm)}</div>
                    <small>Source: ${result.source}, ID: ${result.id}</small>
                `;
                
                resultItem.addEventListener('click', function() {
                    loadConversation(result.source, result.id);
                });
                
                resultsPanel.appendChild(resultItem);
            }
        }
        
        function loadConversation(source, id) {
            const detailTitle = document.getElementById('detailTitle');
            const detailContent = document.getElementById('detailContent');
            
            detailTitle.textContent = 'Loading...';
            detailContent.textContent = '';
            
            fetch(`/conversation?source=${encodeURIComponent(source)}&id=${encodeURIComponent(id)}`)
                .then(response => response.json())
                .then(data => {
                    detailTitle.textContent = data.title;
                    detailContent.textContent = data.content;
                })
                .catch(error => {
                    detailTitle.textContent = 'Error';
                    detailContent.textContent = `Failed to load conversation: ${error}`;
                });
        }
        
        function highlightText(text, searchTerm) {
            if (!searchTerm || !text) return text;
            
            // Simple case-insensitive replacement
            const regex = new RegExp(searchTerm.replace(/[.*+?^${}()|[\]\]/g, '\{{@CAPTURE_INPUT_CONTENT:repomix-output}}'), 'gi');
            return text.replace(regex, match => `<span class="highlight">${match}</span>`);
        }
    </script>
</body>
</html>

================
File: templates/index.html
================
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ChatGPT Conversation Dashboard</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.2.3/dist/css/bootstrap.min.css">
    <style>
        body { padding-top: 20px; }
        .conversation { margin-bottom: 20px; }
        #wordcloud-img { max-width: 100%; height: auto; }
        .search-result { cursor: pointer; }
        .search-result:hover { background-color: #f8f9fa; }
        .nav-tabs { margin-bottom: 20px; }
        #conversation-viewer { max-height: 600px; overflow-y: auto; white-space: pre-wrap; }
        mark { background-color: yellow; }
    </style>
</head>
<body>
    <div class="container">
        <h1 class="mb-4">ChatGPT Conversation Dashboard</h1>
        
        <ul class="nav nav-tabs" id="myTabs" role="tablist">
            <li class="nav-item" role="presentation">
                <button class="nav-link active" id="search-tab" data-bs-toggle="tab" data-bs-target="#search" 
                        type="button" role="tab" aria-controls="search" aria-selected="true">Search</button>
            </li>
            <li class="nav-item" role="presentation">
                <button class="nav-link" id="analytics-tab" data-bs-toggle="tab" data-bs-target="#analytics" 
                        type="button" role="tab" aria-controls="analytics" aria-selected="false">Analytics</button>
            </li>
        </ul>
        
        <div class="tab-content" id="myTabContent">
            <!-- Search Tab -->
            <div class="tab-pane fade show active" id="search" role="tabpanel" aria-labelledby="search-tab">
                <div class="row mb-4">
                    <div class="col">
                        <div class="input-group">
                            <input type="text" id="search-input" class="form-control" placeholder="Search conversations...">
                            <button class="btn btn-primary" id="search-button">Search</button>
                        </div>
                    </div>
                </div>
                
                <div class="row">
                    <div class="col-md-5">
                        <div id="search-results" class="list-group"></div>
                    </div>
                    <div class="col-md-7">
                        <div class="card">
                            <div class="card-header" id="conversation-title">Select a conversation</div>
                            <div class="card-body">
                                <div id="conversation-viewer">
                                    <p class="text-muted">Conversation content will appear here</p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            
            <!-- Analytics Tab -->
            <div class="tab-pane fade" id="analytics" role="tabpanel" aria-labelledby="analytics-tab">
                <div class="row mb-4">
                    <div class="col-md-6">
                        <div class="card">
                            <div class="card-header">Statistics</div>
                            <div class="card-body">
                                <div id="stats-container">Loading statistics...</div>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="card">
                            <div class="card-header">Topic Distribution</div>
                            <div class="card-body">
                                <canvas id="topics-chart"></canvas>
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="row">
                    <div class="col">
                        <div class="card">
                            <div class="card-header">Word Cloud</div>
                            <div class="card-body text-center">
                                <img id="wordcloud-img" src="" alt="Word Cloud">
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.2.3/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.7.1/dist/chart.min.js"></script>
    <script>
        // Global variables
        let topicsChart = null;
        
        // Load word cloud on analytics tab click
        document.getElementById('analytics-tab').addEventListener('click', function() {
            loadWordCloud();
            loadStats();
        });
        
        // Search functionality
        document.getElementById('search-button').addEventListener('click', performSearch);
        document.getElementById('search-input').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                performSearch();
            }
        });
        
        function performSearch() {
            const query = document.getElementById('search-input').value.trim();
            if (!query) return;
            
            fetch(`/search?q=${encodeURIComponent(query)}`)
                .then(response => response.json())
                .then(data => {
                    displaySearchResults(data.results);
                })
                .catch(error => console.error('Error searching:', error));
        }
        
        function displaySearchResults(results) {
            const resultsContainer = document.getElementById('search-results');
            resultsContainer.innerHTML = '';
            
            if (results.length === 0) {
                resultsContainer.innerHTML = '<p class="text-muted">No results found</p>';
                return;
            }
            
            results.forEach(result => {
                const resultItem = document.createElement('div');
                resultItem.classList.add('list-group-item', 'search-result');
                resultItem.innerHTML = `
                    <h5 class="mb-1">${result.title}</h5>
                    <p class="mb-1">${result.highlight}</p>
                    <small class="text-muted">Source: ${result.source}, ID: ${result.id}</small>
                `;
                
                resultItem.addEventListener('click', () => {
                    loadConversation(result.source, result.id);
                });
                
                resultsContainer.appendChild(resultItem);
            });
        }
        
        function loadConversation(source, id) {
            fetch(`/conversation/${source}/${id}`)
                .then(response => response.json())
                .then(data => {
                    document.getElementById('conversation-title').textContent = data.title;
                    document.getElementById('conversation-viewer').textContent = data.content;
                })
                .catch(error => console.error('Error loading conversation:', error));
        }
        
        function loadWordCloud() {
            fetch('/wordcloud')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('wordcloud-img').src = `data:image/png;base64,${data.wordcloud}`;
                })
                .catch(error => console.error('Error loading word cloud:', error));
        }
        
        function loadStats() {
            fetch('/stats')
                .then(response => response.json())
                .then(data => {
                    displayStats(data);
                    displayTopicsChart(data.topic_distribution);
                })
                .catch(error => console.error('Error loading stats:', error));
        }
        
        function displayStats(stats) {
            const statsContainer = document.getElementById('stats-container');
            statsContainer.innerHTML = `
                <p><strong>Total Conversations:</strong> ${stats.total_files + stats.total_dialogues}</p>
                <p><strong>Files Database Entries:</strong> ${stats.total_files}</p>
                <p><strong>Dialogue Database Entries:</strong> ${stats.total_dialogues}</p>
                <p><strong>Average Conversation Length:</strong> ${Math.round(stats.average_length)} characters</p>
            `;
        }
        
        function displayTopicsChart(topicDistribution) {
            const ctx = document.getElementById('topics-chart').getContext('2d');
            
            // If chart already exists, destroy it
            if (topicsChart) {
                topicsChart.destroy();
            }
            
            // Prepare data
            const labels = Object.keys(topicDistribution);
            const data = Object.values(topicDistribution);
            
            // Create chart
            topicsChart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'Topic Frequency',
                        data: data,
                        backgroundColor: 'rgba(54, 162, 235, 0.5)',
                        borderColor: 'rgba(54, 162, 235, 1)',
                        borderWidth: 1
                    }]
                },
                options: {
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    },
                    plugins: {
                        legend: {
                            display: false
                        }
                    }
                }
            });
        }
    </script>
</body>
</html>

================
File: .gitignore
================
# Byte-compiled / optimized / DLL files
__pycache__/
*.py[cod]
*$py.class

# C extensions
*.so

# Distribution / packaging
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# PyInstaller
*.manifest
*.spec

# Installer logs
pip-log.txt
pip-delete-this-directory.txt

# Unit test / coverage reports
htmlcov/
.tox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
.hypothesis/
.pytest_cache/

# Translations
*.mo
*.pot

# Django stuff:
*.log
local_settings.py
db.sqlite3

# Flask stuff:
instance/
.webassets-cache

# Scrapy stuff:
.scrapy

# Sphinx documentation
docs/_build/

# PyBuilder
target/

# Jupyter Notebook
.ipynb_checkpoints

# pyenv
.python-version

# celery beat schedule file
celerybeat-schedule

# SageMath parsed files
*.sage.py

# Environments
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# Spyder project settings
.spyderproject
.spyproject

# Rope project settings
.ropeproject

# mkdocs documentation
/site

# mypy
.mypy_cache/

# IDE settings
.idea/
.vscode/

# Database files
*.db
*.db-shm
*.db-wal
*.sqlite
*.sqlite3

# Temporary files
*.swp
*.swo
*~
.~*

# OS generated files
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db

# Archive files
*.zip
*.tar.gz
*.tgz
*.rar

# Project specific
CHATGPT/

================
File: chatgpt_dashboard.py
================
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import io
import base64
from flask import Flask, render_template, request, jsonify
from wordcloud import WordCloud
import re
import os
from collections import Counter
import json
from datetime import datetime

app = Flask(__name__)

# Ensure the static and templates directories exist
os.makedirs('static', exist_ok=True)
os.makedirs('templates', exist_ok=True)

def get_db_connection(db_path):
    """Create a database connection to the SQLite database"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn

def search_conversations(query, limit=100):
    """Search conversations in both databases"""
    results = []
    
    # Search in CHATGPT_files.db
    conn = get_db_connection('CHATGPT_files.db')
    file_results = conn.execute(
        "SELECT id, filename, substr(text_content, 1, 500) as content_preview FROM files "
        "WHERE text_content LIKE ? ORDER BY id LIMIT ?", 
        (f'%{query}%', limit)
    ).fetchall()
    
    for row in file_results:
        results.append({
            'id': row['id'],
            'source': 'files',
            'title': row['filename'],
            'preview': row['content_preview'],
            'highlight': highlight_search_term(row['content_preview'], query)
        })
    conn.close()
    
    # Search in dialogueEXP2.db
    conn = get_db_connection('dialogueEXP2.db')
    dialogue_results = conn.execute(
        "SELECT id, substr(user_ChatGPT_PAIR, 1, 500) as content_preview FROM dialogue "
        "WHERE user_ChatGPT_PAIR LIKE ? ORDER BY id LIMIT ?", 
        (f'%{query}%', limit)
    ).fetchall()
    
    for row in dialogue_results:
        preview = row['content_preview']
        # Extract a title from the first line of content
        title = preview.split('\n')[0] if '\n' in preview else preview[:50] + '...'
        
        results.append({
            'id': row['id'],
            'source': 'dialogue',
            'title': title,
            'preview': preview,
            'highlight': highlight_search_term(preview, query)
        })
    conn.close()
    
    return results

def highlight_search_term(text, query):
    """Highlight the search term in the text"""
    if not query or not text:
        return text
    
    # Simple case-insensitive replacement
    pattern = re.compile(re.escape(query), re.IGNORECASE)
    return pattern.sub(f'<mark>{query}</mark>', text)

def get_conversation_by_id(source, id):
    """Get full conversation by ID and source"""
    if source == 'files':
        conn = get_db_connection('CHATGPT_files.db')
        result = conn.execute(
            "SELECT filename, text_content FROM files WHERE id = ?", (id,)
        ).fetchone()
        conn.close()
        
        if result:
            return {
                'title': result['filename'],
                'content': result['text_content']
            }
    
    elif source == 'dialogue':
        conn = get_db_connection('dialogueEXP2.db')
        result = conn.execute(
            "SELECT user_ChatGPT_PAIR FROM dialogue WHERE id = ?", (id,)
        ).fetchone()
        conn.close()
        
        if result:
            content = result['user_ChatGPT_PAIR']
            title = content.split('\n')[0] if '\n' in content else content[:50] + '...'
            return {
                'title': title,
                'content': content
            }
    
    return None

def generate_word_cloud():
    """Generate word cloud from all conversations"""
    all_text = ""
    
    # Get text from CHATGPT_files.db
    conn = get_db_connection('CHATGPT_files.db')
    files_results = conn.execute("SELECT text_content FROM files").fetchall()
    conn.close()
    
    for row in files_results:
        all_text += " " + row['text_content']
    
    # Get text from dialogueEXP2.db
    conn = get_db_connection('dialogueEXP2.db')
    dialogue_results = conn.execute("SELECT user_ChatGPT_PAIR FROM dialogue").fetchall()
    conn.close()
    
    for row in dialogue_results:
        all_text += " " + row['user_ChatGPT_PAIR']
    
    # Generate word cloud
    stopwords = {'the', 'a', 'to', 'and', 'is', 'in', 'it', 'I', 'that', 'had', 'on', 'for', 'you', 'ChatGPT', 'user', 'of', 'with', 'as', 'are', 'this', 'be', 'from', 'have', 'at', 'or', 'was', 'by', 'they', 'an', 'but', 'not', 'if', 'were', 'we', 'what', 'when', 'how', 'there', 'can', 'all', 'been', 'would', 'their', 'will', 'which', 'your', 'has'}
    wordcloud = WordCloud(width=800, height=400, background_color='white', stopwords=stopwords, max_words=100).generate(all_text)
    
    # Save the word cloud to a base64 encoded image
    img = io.BytesIO()
    plt.figure(figsize=(10, 5))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(img, format='png')
    plt.close()
    img.seek(0)
    
    return base64.b64encode(img.getvalue()).decode()

def get_conversation_stats():
    """Get statistics about the conversations"""
    stats = {
        'total_files': 0,
        'total_dialogues': 0,
        'topic_distribution': {},
        'average_length': 0
    }
    
    # Get stats from CHATGPT_files.db
    conn = get_db_connection('CHATGPT_files.db')
    stats['total_files'] = conn.execute("SELECT COUNT(*) FROM files").fetchone()[0]
    
    # Extract topics from filenames
    topics = []
    for row in conn.execute("SELECT filename FROM files").fetchall():
        filename = row['filename']
        # Extract potential topic from filename (before first space or special character)
        match = re.search(r'^([A-Za-z0-9]+)', filename)
        if match:
            topics.append(match.group(1))
    
    # Close connection
    conn.close()
    
    # Get stats from dialogueEXP2.db
    conn = get_db_connection('dialogueEXP2.db')
    stats['total_dialogues'] = conn.execute("SELECT COUNT(*) FROM dialogue").fetchone()[0]
    
    # Get average length of conversations
    total_length = 0
    count = 0
    
    # From files
    conn = get_db_connection('CHATGPT_files.db')
    for row in conn.execute("SELECT length(text_content) as len FROM files").fetchall():
        total_length += row['len']
        count += 1
    conn.close()
    
    # From dialogue
    conn = get_db_connection('dialogueEXP2.db')
    for row in conn.execute("SELECT length(user_ChatGPT_PAIR) as len FROM dialogue").fetchall():
        total_length += row['len']
        count += 1
    conn.close()
    
    if count > 0:
        stats['average_length'] = total_length / count
    
    # Get topic distribution
    topic_counter = Counter(topics)
    stats['topic_distribution'] = {k: v for k, v in topic_counter.most_common(10)}
    
    return stats

@app.route('/')
def index():
    """Render the home page"""
    return render_template('index.html')

@app.route('/search')
def search():
    """Search the conversations"""
    query = request.args.get('q', '')
    if not query:
        return jsonify({'results': []})
    
    results = search_conversations(query)
    return jsonify({'results': results})

@app.route('/conversation/<source>/<int:id>')
def get_conversation(source, id):
    """Get a specific conversation"""
    conversation = get_conversation_by_id(source, id)
    if conversation:
        return jsonify(conversation)
    return jsonify({'error': 'Conversation not found'}), 404

@app.route('/wordcloud')
def wordcloud():
    """Generate and return word cloud"""
    word_cloud_b64 = generate_word_cloud()
    return jsonify({'wordcloud': word_cloud_b64})

@app.route('/stats')
def stats():
    """Get statistics about the conversations"""
    return jsonify(get_conversation_stats())

# Create HTML templates
with open('templates/index.html', 'w') as f:
    f.write("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ChatGPT Conversation Dashboard</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.2.3/dist/css/bootstrap.min.css">
    <style>
        body { padding-top: 20px; }
        .conversation { margin-bottom: 20px; }
        #wordcloud-img { max-width: 100%; height: auto; }
        .search-result { cursor: pointer; }
        .search-result:hover { background-color: #f8f9fa; }
        .nav-tabs { margin-bottom: 20px; }
        #conversation-viewer { max-height: 600px; overflow-y: auto; white-space: pre-wrap; }
        mark { background-color: yellow; }
    </style>
</head>
<body>
    <div class="container">
        <h1 class="mb-4">ChatGPT Conversation Dashboard</h1>
        
        <ul class="nav nav-tabs" id="myTabs" role="tablist">
            <li class="nav-item" role="presentation">
                <button class="nav-link active" id="search-tab" data-bs-toggle="tab" data-bs-target="#search" 
                        type="button" role="tab" aria-controls="search" aria-selected="true">Search</button>
            </li>
            <li class="nav-item" role="presentation">
                <button class="nav-link" id="analytics-tab" data-bs-toggle="tab" data-bs-target="#analytics" 
                        type="button" role="tab" aria-controls="analytics" aria-selected="false">Analytics</button>
            </li>
        </ul>
        
        <div class="tab-content" id="myTabContent">
            <!-- Search Tab -->
            <div class="tab-pane fade show active" id="search" role="tabpanel" aria-labelledby="search-tab">
                <div class="row mb-4">
                    <div class="col">
                        <div class="input-group">
                            <input type="text" id="search-input" class="form-control" placeholder="Search conversations...">
                            <button class="btn btn-primary" id="search-button">Search</button>
                        </div>
                    </div>
                </div>
                
                <div class="row">
                    <div class="col-md-5">
                        <div id="search-results" class="list-group"></div>
                    </div>
                    <div class="col-md-7">
                        <div class="card">
                            <div class="card-header" id="conversation-title">Select a conversation</div>
                            <div class="card-body">
                                <div id="conversation-viewer">
                                    <p class="text-muted">Conversation content will appear here</p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            
            <!-- Analytics Tab -->
            <div class="tab-pane fade" id="analytics" role="tabpanel" aria-labelledby="analytics-tab">
                <div class="row mb-4">
                    <div class="col-md-6">
                        <div class="card">
                            <div class="card-header">Statistics</div>
                            <div class="card-body">
                                <div id="stats-container">Loading statistics...</div>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="card">
                            <div class="card-header">Topic Distribution</div>
                            <div class="card-body">
                                <canvas id="topics-chart"></canvas>
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="row">
                    <div class="col">
                        <div class="card">
                            <div class="card-header">Word Cloud</div>
                            <div class="card-body text-center">
                                <img id="wordcloud-img" src="" alt="Word Cloud">
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.2.3/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.7.1/dist/chart.min.js"></script>
    <script>
        // Global variables
        let topicsChart = null;
        
        // Load word cloud on analytics tab click
        document.getElementById('analytics-tab').addEventListener('click', function() {
            loadWordCloud();
            loadStats();
        });
        
        // Search functionality
        document.getElementById('search-button').addEventListener('click', performSearch);
        document.getElementById('search-input').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                performSearch();
            }
        });
        
        function performSearch() {
            const query = document.getElementById('search-input').value.trim();
            if (!query) return;
            
            fetch(`/search?q=${encodeURIComponent(query)}`)
                .then(response => response.json())
                .then(data => {
                    displaySearchResults(data.results);
                })
                .catch(error => console.error('Error searching:', error));
        }
        
        function displaySearchResults(results) {
            const resultsContainer = document.getElementById('search-results');
            resultsContainer.innerHTML = '';
            
            if (results.length === 0) {
                resultsContainer.innerHTML = '<p class="text-muted">No results found</p>';
                return;
            }
            
            results.forEach(result => {
                const resultItem = document.createElement('div');
                resultItem.classList.add('list-group-item', 'search-result');
                resultItem.innerHTML = `
                    <h5 class="mb-1">${result.title}</h5>
                    <p class="mb-1">${result.highlight}</p>
                    <small class="text-muted">Source: ${result.source}, ID: ${result.id}</small>
                `;
                
                resultItem.addEventListener('click', () => {
                    loadConversation(result.source, result.id);
                });
                
                resultsContainer.appendChild(resultItem);
            });
        }
        
        function loadConversation(source, id) {
            fetch(`/conversation/${source}/${id}`)
                .then(response => response.json())
                .then(data => {
                    document.getElementById('conversation-title').textContent = data.title;
                    document.getElementById('conversation-viewer').textContent = data.content;
                })
                .catch(error => console.error('Error loading conversation:', error));
        }
        
        function loadWordCloud() {
            fetch('/wordcloud')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('wordcloud-img').src = `data:image/png;base64,${data.wordcloud}`;
                })
                .catch(error => console.error('Error loading word cloud:', error));
        }
        
        function loadStats() {
            fetch('/stats')
                .then(response => response.json())
                .then(data => {
                    displayStats(data);
                    displayTopicsChart(data.topic_distribution);
                })
                .catch(error => console.error('Error loading stats:', error));
        }
        
        function displayStats(stats) {
            const statsContainer = document.getElementById('stats-container');
            statsContainer.innerHTML = `
                <p><strong>Total Conversations:</strong> ${stats.total_files + stats.total_dialogues}</p>
                <p><strong>Files Database Entries:</strong> ${stats.total_files}</p>
                <p><strong>Dialogue Database Entries:</strong> ${stats.total_dialogues}</p>
                <p><strong>Average Conversation Length:</strong> ${Math.round(stats.average_length)} characters</p>
            `;
        }
        
        function displayTopicsChart(topicDistribution) {
            const ctx = document.getElementById('topics-chart').getContext('2d');
            
            // If chart already exists, destroy it
            if (topicsChart) {
                topicsChart.destroy();
            }
            
            // Prepare data
            const labels = Object.keys(topicDistribution);
            const data = Object.values(topicDistribution);
            
            // Create chart
            topicsChart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'Topic Frequency',
                        data: data,
                        backgroundColor: 'rgba(54, 162, 235, 0.5)',
                        borderColor: 'rgba(54, 162, 235, 1)',
                        borderWidth: 1
                    }]
                },
                options: {
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    },
                    plugins: {
                        legend: {
                            display: false
                        }
                    }
                }
            });
        }
    </script>
</body>
</html>
    """)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

================
File: chatgpt_data_analyzer.py
================
#!/usr/bin/env python3
"""
ChatGPT Data Analyzer - Extract insights from ChatGPT database files

This script extracts insights from the CHATGPT_files.db and dialogueEXP2.db databases.
It demonstrates how to programmatically analyze the conversation data.

Usage:
    python chatgpt_data_analyzer.py

Output:
    Various analysis results will be printed to the console.
    Optionally saves visualizations to the 'analysis_output' directory.
"""

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
import re
from collections import Counter
from wordcloud import WordCloud
import nltk
from nltk.corpus import stopwords
from datetime import datetime

# Create output directory
output_dir = 'analysis_output'
os.makedirs(output_dir, exist_ok=True)

# Initialize NLTK (uncomment if running for the first time)
# nltk.download('stopwords')
# nltk.download('punkt')

def get_db_connection(db_path):
    """Create a database connection to the SQLite database"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def load_files_data():
    """Load data from the CHATGPT_files.db database"""
    conn = get_db_connection('CHATGPT_files.db')
    query = "SELECT id, filename, text_content, format FROM files"
    df = pd.DataFrame(conn.execute(query).fetchall())
    conn.close()
    return df

def load_dialogue_data():
    """Load data from the dialogueEXP2.db database"""
    conn = get_db_connection('dialogueEXP2.db')
    query = "SELECT id, user_ChatGPT_PAIR FROM dialogue"
    df = pd.DataFrame(conn.execute(query).fetchall())
    conn.close()
    return df

def extract_conversations(dialogue_df):
    """Extract user and ChatGPT messages from dialogue data"""
    conversations = []
    
    for _, row in dialogue_df.iterrows():
        text = row['user_ChatGPT_PAIR']
        
        # Split the conversation into user and ChatGPT parts
        parts = re.split(r'(?:^|\n)(?:user|ChatGPT)\n', text, flags=re.IGNORECASE)
        parts = [p.strip() for p in parts if p.strip()]
        
        if parts:
            conversations.append({
                'id': row['id'],
                'parts': parts,
                'full_text': text
            })
    
    return conversations

def extract_topics_from_filenames(files_df):
    """Extract potential topics from filenames"""
    topics = []
    
    for filename in files_df['filename']:
        # Extract first word or characters before special characters
        match = re.search(r'^([A-Za-z0-9]+)', filename)
        if match:
            topics.append(match.group(1))
    
    return topics

def analyze_word_frequency(files_df, dialogue_df):
    """Analyze word frequency across all conversations"""
    # Combine all text
    all_text = " ".join(files_df['text_content'].astype(str))
    if 'user_ChatGPT_PAIR' in dialogue_df.columns:
        all_text += " " + " ".join(dialogue_df['user_ChatGPT_PAIR'].astype(str))
    
    # Tokenize
    words = re.findall(r'\b[A-Za-z]{3,}\b', all_text.lower())
    
    # Remove stopwords
    stop_words = set(stopwords.words('english'))
    custom_stopwords = {'user', 'chatgpt', 'would', 'could', 'also', 'using', 'used'}
    stop_words.update(custom_stopwords)
    
    filtered_words = [word for word in words if word not in stop_words]
    
    # Count words
    word_counts = Counter(filtered_words)
    
    return word_counts

def generate_word_cloud(word_counts):
    """Generate and save word cloud from word counts"""
    wordcloud = WordCloud(width=1200, height=800, background_color='white', max_words=100).generate_from_frequencies(word_counts)
    
    plt.figure(figsize=(12, 8))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/wordcloud.png', dpi=300)
    plt.close()

def plot_top_topics(topics):
    """Plot top conversation topics"""
    topic_counts = Counter(topics)
    top_topics = topic_counts.most_common(15)
    
    labels = [item[0] for item in top_topics]
    values = [item[1] for item in top_topics]
    
    plt.figure(figsize=(12, 8))
    bars = plt.bar(labels, values, color='skyblue')
    plt.xticks(rotation=45, ha='right')
    plt.xlabel('Topic Prefix')
    plt.ylabel('Frequency')
    plt.title('Most Common Topics from Filenames')
    plt.tight_layout()
    
    # Add value labels on top of bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                 f'{height:.0f}', ha='center', va='bottom')
    
    plt.savefig(f'{output_dir}/top_topics.png', dpi=300)
    plt.close()

def analyze_message_lengths(conversations):
    """Analyze message lengths in conversations"""
    user_lengths = []
    chatgpt_lengths = []
    
    for conv in conversations:
        parts = conv['parts']
        
        # Simple heuristic: even parts are user, odd parts are ChatGPT
        # This is a simplification and might need adjustment
        for i, part in enumerate(parts):
            if i % 2 == 0:  # User message (starting with 0)
                user_lengths.append(len(part))
            else:  # ChatGPT message
                chatgpt_lengths.append(len(part))
    
    plt.figure(figsize=(12, 6))
    
    plt.subplot(1, 2, 1)
    plt.hist(user_lengths, bins=30, alpha=0.7, color='blue')
    plt.title('User Message Lengths')
    plt.xlabel('Character Count')
    plt.ylabel('Frequency')
    
    plt.subplot(1, 2, 2)
    plt.hist(chatgpt_lengths, bins=30, alpha=0.7, color='green')
    plt.title('ChatGPT Message Lengths')
    plt.xlabel('Character Count')
    plt.ylabel('Frequency')
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/message_lengths.png', dpi=300)
    plt.close()
    
    return {
        'user_avg': np.mean(user_lengths) if user_lengths else 0,
        'chatgpt_avg': np.mean(chatgpt_lengths) if chatgpt_lengths else 0,
        'user_max': max(user_lengths) if user_lengths else 0,
        'chatgpt_max': max(chatgpt_lengths) if chatgpt_lengths else 0
    }

def print_statistics(files_df, dialogue_df, length_stats, word_counts):
    """Print various statistics about the conversations"""
    print("\n" + "="*60)
    print("CHATGPT CONVERSATION ANALYSIS")
    print("="*60)
    
    print(f"\nAnalysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    print("\n" + "-"*60)
    print("GENERAL STATISTICS")
    print("-"*60)
    print(f"Total files in database: {len(files_df)}")
    print(f"Total dialogues in database: {len(dialogue_df)}")
    print(f"Total conversations: {len(files_df) + len(dialogue_df)}")
    
    print("\n" + "-"*60)
    print("MESSAGE LENGTH STATISTICS")
    print("-"*60)
    print(f"Average user message length: {length_stats['user_avg']:.2f} characters")
    print(f"Average ChatGPT message length: {length_stats['chatgpt_avg']:.2f} characters")
    print(f"Longest user message: {length_stats['user_max']} characters")
    print(f"Longest ChatGPT message: {length_stats['chatgpt_max']} characters")
    
    print("\n" + "-"*60)
    print("TOP 20 WORDS")
    print("-"*60)
    for word, count in word_counts.most_common(20):
        print(f"{word}: {count}")

  print("\n" + "-"*60)
    print("VISUALIZATION FILES")
    print("-"*60)
    print(f"Word cloud: {output_dir}/wordcloud.png")
    print(f"Topic distribution: {output_dir}/top_topics.png")
    print(f"Message length distribution: {output_dir}/message_lengths.png")

  print("\n" + "="*60)
    print("Analysis complete! Files saved to the 'analysis_output' directory.")
    print("="*60 + "\n")

def main():
    # Load data
    print("Loading data from databases...")
    files_df = load_files_data()
    dialogue_df = load_dialogue_data()
    
    # Process conversations
    print("Processing conversations...")
    conversations = extract_conversations(dialogue_df)
    topics = extract_topics_from_filenames(files_df)
    
    # Analyze data
    print("Analyzing word frequency...")
    word_counts = analyze_word_frequency(files_df, dialogue_df)
    
    print("Generating visualizations...")
    generate_word_cloud(word_counts)
    plot_top_topics(topics)
    length_stats = analyze_message_lengths(conversations)
    
    # Print statistics
    print_statistics(files_df, dialogue_df, length_stats, word_counts)

if __name__ == "__main__":
    main()

================
File: chatgpt_full_text_indexer.py
================
#!/usr/bin/env python3
"""
ChatGPT Full-Text Indexer

This script creates full-text search indexes for your ChatGPT databases
to enable fast and powerful searching capabilities. It uses SQLite's built-in
FTS5 extension to create virtual tables that index your conversation content.

Usage:
    python chatgpt_full_text_indexer.py [--search TERM]
    
    --search TERM    Search the indexed databases for the given term
"""

import sqlite3
import os
import sys
import argparse
import time
import json
from datetime import datetime

# Name for the indexing database
FTS_DB = 'chatgpt_search_index.db'

def get_db_connection(db_path):
    """Create a database connection to the SQLite database"""
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        print(f"Error connecting to database {db_path}: {e}")
        return None

def check_fts5_support():
    """Check if SQLite supports FTS5"""
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    
    try:
        cursor.execute('CREATE VIRTUAL TABLE temp_fts USING fts5(content)')
        conn.close()
        return True
    except sqlite3.Error:
        conn.close()
        return False

def create_index_db():
    """Create the FTS index database"""
    conn = get_db_connection(FTS_DB)
    if not conn:
        return False
    
    try:
        # Create a table to store metadata about our indexes
        conn.execute('''
            CREATE TABLE IF NOT EXISTS index_metadata (
                id INTEGER PRIMARY KEY,
                source_db TEXT NOT NULL,
                source_table TEXT NOT NULL,
                indexed_count INTEGER NOT NULL,
                last_indexed TEXT NOT NULL
            )
        ''')
        
        # Create FTS5 virtual table for CHATGPT_files.db
        conn.execute('''
            CREATE VIRTUAL TABLE IF NOT EXISTS files_fts USING fts5(
                id, 
                filename, 
                text_content, 
                source_id
            )
        ''')
        
        # Create FTS5 virtual table for dialogueEXP2.db
        conn.execute('''
            CREATE VIRTUAL TABLE IF NOT EXISTS dialogue_fts USING fts5(
                id, 
                title,
                text_content,
                source_id
            )
        ''')
        
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"Error creating index database: {e}")
        if conn:
            conn.close()
        return False

def extract_title_from_content(content, max_length=50):
    """Extract a title from conversation content"""
    # Try to get the first line
    first_line = content.split('\n', 1)[0].strip()
    
    # Remove user/ChatGPT prefixes if present
    import re
    first_line = re.sub(r'^(?:user|ChatGPT)\s*', '', first_line, flags=re.IGNORECASE)
    
    # Truncate if too long
    if len(first_line) > max_length:
        first_line = first_line[:max_length] + "..."
    
    return first_line if first_line else "Untitled Conversation"

def index_files_db():
    """Index the CHATGPT_files.db database"""
    print("Indexing CHATGPT_files.db...")
    
    # Connect to the source and target databases
    source_conn = get_db_connection('CHATGPT_files.db')
    if not source_conn:
        return 0
    
    target_conn = get_db_connection(FTS_DB)
    if not target_conn:
        source_conn.close()
        return 0
    
    try:
        # First, clear existing records
        target_conn.execute("DELETE FROM files_fts")
        
        # Get all records from the source database
        cursor = source_conn.execute("SELECT id, filename, text_content FROM files")
        
        # Prepare the insert statement
        insert_stmt = target_conn.prepare('''
            INSERT INTO files_fts (id, filename, text_content, source_id)
            VALUES (?, ?, ?, ?)
        ''')
        
        count = 0
        # Start a transaction for better performance
        target_conn.execute("BEGIN TRANSACTION")
        
        for row in cursor:
            # Insert into the FTS table
            insert_stmt.execute((
                str(count),  # Generate a sequential ID for the FTS table
                row['filename'],
                row['text_content'],
                str(row['id'])  # Store the original ID as source_id
            ))
            count += 1
        
        # Commit the transaction
        target_conn.execute("COMMIT")
        
        # Update metadata
        target_conn.execute('''
            INSERT OR REPLACE INTO index_metadata 
            (source_db, source_table, indexed_count, last_indexed)
            VALUES (?, ?, ?, ?)
        ''', ('CHATGPT_files.db', 'files', count, datetime.now().isoformat()))
        
        target_conn.commit()
        print(f"  Indexed {count} records from CHATGPT_files.db")
        
        source_conn.close()
        target_conn.close()
        return count
    except Exception as e:
        print(f"Error indexing CHATGPT_files.db: {e}")
        if target_conn:
            target_conn.execute("ROLLBACK")
            target_conn.close()
        if source_conn:
            source_conn.close()
        return 0

def index_dialogue_db():
    """Index the dialogueEXP2.db database"""
    print("Indexing dialogueEXP2.db...")
    
    # Connect to the source and target databases
    source_conn = get_db_connection('dialogueEXP2.db')
    if not source_conn:
        return 0
    
    target_conn = get_db_connection(FTS_DB)
    if not target_conn:
        source_conn.close()
        return 0
    
    try:
        # First, clear existing records
        target_conn.execute("DELETE FROM dialogue_fts")
        
        # Get all records from the source database
        cursor = source_conn.execute("SELECT id, user_ChatGPT_PAIR FROM dialogue")
        
        # Prepare the insert statement
        insert_stmt = target_conn.prepare('''
            INSERT INTO dialogue_fts (id, title, text_content, source_id)
            VALUES (?, ?, ?, ?)
        ''')
        
        count = 0
        # Start a transaction for better performance
        target_conn.execute("BEGIN TRANSACTION")
        
        for row in cursor:
            content = row['user_ChatGPT_PAIR']
            title = extract_title_from_content(content)
            
            # Insert into the FTS table
            insert_stmt.execute((
                str(count),  # Generate a sequential ID for the FTS table
                title,
                content,
                str(row['id'])  # Store the original ID as source_id
            ))
            count += 1
        
        # Commit the transaction
        target_conn.execute("COMMIT")
        
        # Update metadata
        target_conn.execute('''
            INSERT OR REPLACE INTO index_metadata 
            (source_db, source_table, indexed_count, last_indexed)
            VALUES (?, ?, ?, ?)
        ''', ('dialogueEXP2.db', 'dialogue', count, datetime.now().isoformat()))
        
        target_conn.commit()
        print(f"  Indexed {count} records from dialogueEXP2.db")
        
        source_conn.close()
        target_conn.close()
        return count
    except Exception as e:
        print(f"Error indexing dialogueEXP2.db: {e}")
        if target_conn:
            target_conn.execute("ROLLBACK")
            target_conn.close()
        if source_conn:
            source_conn.close()
        return 0

def search_index(query, limit=100):
    """Search the index with FTS5 query syntax"""
    conn = get_db_connection(FTS_DB)
    if not conn:
        return []
    
    results = []
    
    try:
        # Search the files index
        files_cursor = conn.execute('''
            SELECT id, filename AS title, snippet(files_fts, 2, '<mark>', '</mark>', '...', 15) AS content_preview, source_id
            FROM files_fts 
            WHERE files_fts MATCH ? 
            ORDER BY rank
            LIMIT ?
        ''', (query, limit // 2))
        
        for row in files_cursor:
            results.append({
                'id': row['source_id'],
                'source': 'files',
                'title': row['title'],
                'preview': row['content_preview'],
                'rank': len(results) + 1
            })
        
        # Search the dialogue index
        dialogue_cursor = conn.execute('''
            SELECT id, title, snippet(dialogue_fts, 2, '<mark>', '</mark>', '...', 15) AS content_preview, source_id
            FROM dialogue_fts 
            WHERE dialogue_fts MATCH ? 
            ORDER BY rank
            LIMIT ?
        ''', (query, limit // 2))
        
        for row in dialogue_cursor:
            results.append({
                'id': row['source_id'],
                'source': 'dialogue',
                'title': row['title'],
                'preview': row['content_preview'],
                'rank': len(results) + 1
            })
        
        conn.close()
        
        # Sort by relevance
        results.sort(key=lambda x: x['rank'])
        
        return results
    except Exception as e:
        print(f"Error searching index: {e}")
        if conn:
            conn.close()
        return []

def get_index_statistics():
    """Get statistics about the indexed data"""
    conn = get_db_connection(FTS_DB)
    if not conn:
        return {}
    
    try:
        stats = {
            'total_indexed': 0,
            'files_count': 0,
            'dialogue_count': 0,
            'last_indexed': None,
            'sources': []
        }
        
        for row in conn.execute("SELECT * FROM index_metadata"):
            stats['sources'].append({
                'db': row['source_db'],
                'table': row['source_table'],
                'count': row['indexed_count'],
                'last_indexed': row['last_indexed']
            })
            
            stats['total_indexed'] += row['indexed_count']
            
            if row['source_db'] == 'CHATGPT_files.db':
                stats['files_count'] = row['indexed_count']
            elif row['source_db'] == 'dialogueEXP2.db':
                stats['dialogue_count'] = row['indexed_count']
            
            if not stats['last_indexed'] or row['last_indexed'] > stats['last_indexed']:
                stats['last_indexed'] = row['last_indexed']
        
        conn.close()
        return stats
    except Exception as e:
        print(f"Error getting index statistics: {e}")
        if conn:
            conn.close()
        return {}

def print_search_results(results):
    """Print search results to the console"""
    if not results:
        print("No results found.")
        return
    
    print(f"\nFound {len(results)} results:\n")
    
    for i, result in enumerate(results):
        print(f"{i+1}. [{result['source']}] {result['title']}")
        
        # Clean up the preview for terminal display
        import re
        preview = re.sub(r'</?mark>', '\033[1;33m', result['preview'])
        preview = preview.replace('\033[1;33m\033[1;33m', '\033[0m')
        if not preview.endswith('\033[0m'):
            preview += '\033[0m'
        
        print(f"   {preview}")
        print()

def print_search_help():
    """Print help text for FTS5 search syntax"""
    print("""
Full-Text Search Help
=====================

Basic Searches:
  word             - Find entries containing 'word'
  word1 word2      - Find entries containing both 'word1' AND 'word2'
  "exact phrase"   - Find entries with the exact phrase

Advanced Syntax:
  word1 OR word2   - Find entries with either 'word1' OR 'word2'
  word*            - Prefix search (finds 'words', 'wordsmith', etc.)
  NOT word         - Exclude entries containing 'word'
  NEAR(word1,word2)- Find where 'word1' is near 'word2'

Examples:
  python chatgpt_full_text_indexer.py --search "machine learning"
  python chatgpt_full_text_indexer.py --search "python OR javascript"
  python chatgpt_full_text_indexer.py --search "code NOT python"
  python chatgpt_full_text_indexer.py --search "NEAR(openai,gpt)"
""")

def interactive_search():
    """Run an interactive search interface"""
    print("\nChatGPT Full-Text Search")
    print("=" * 40)
    
    stats = get_index_statistics()
    if stats:
        print(f"Indexed entries: {stats['total_indexed']} total "
              f"({stats['files_count']} from files, {stats['dialogue_count']} from dialogue)")
        if stats['last_indexed']:
            print(f"Last indexed: {stats['last_indexed']}")
    print("\nType 'help' for search syntax, 'exit' to quit")
    
    while True:
        query = input("\nSearch query: ").strip()
        
        if not query:
            continue
        elif query.lower() == 'exit':
            print("\nExiting search. Goodbye!")
            break
        elif query.lower() == 'help':
            print_search_help()
            continue
        
        start_time = time.time()
        results = search_index(query)
        search_time = time.time() - start_time
        
        print_search_results(results)
        print(f"Search completed in {search_time:.3f} seconds")

def main():
    parser = argparse.ArgumentParser(description='ChatGPT Full-Text Indexer')
    parser.add_argument('--search', help='Search the indexed databases')
    parser.add_argument('--rebuild', action='store_true', help='Force rebuild of the index')
    args = parser.parse_args()
    
    # Check if SQLite supports FTS5
    if not check_fts5_support():
        print("ERROR: Your SQLite version does not support FTS5.")
        print("Please upgrade to a newer version of SQLite to use this tool.")
        return 1
    
    # If the index DB doesn't exist or rebuild is requested, create and populate it
    if not os.path.exists(FTS_DB) or args.rebuild:
        print("Creating full-text search index...")
        if not create_index_db():
            print("Failed to create index database.")
            return 1
        
        files_count = index_files_db()
        dialogue_count = index_dialogue_db()
        
        if files_count == 0 and dialogue_count == 0:
            print("No entries were indexed. Please check your database files.")
            return 1
        
        print(f"Indexing complete! Indexed {files_count + dialogue_count} total entries.")
    
    # If a search term is provided, search the index
    if args.search:
        results = search_index(args.search)
        print_search_results(results)
    elif not args.rebuild:  # If not rebuilding or searching, start interactive mode
        interactive_search()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

================
File: chatgpt_processor.py
================
#!/usr/bin/env python3
import json
import logging
import os
import glob
import subprocess
import string
import hashlib
import sqlite3

'''
ChatGPT Dataset Processor

This script processes ChatGPT conversation data by:
1. Creating a working directory with CHATGPT folder
2. Processing the downloaded ChatGPT dataset zip file
3. Converting conversations to three formats: JSON, HTML, and TEXT
4. Creating a SQLite database to store file information
5. Storing dialogue data in a separate database

Directory structure:
- CHATGPT/JSON - Individual conversation JSON files
- CHATGPT/HTML - HTML formatted conversations
- CHATGPT/TEXT - Plain text formatted conversations
'''

def clean_title(title):
    """Clean a title by removing invalid characters and spaces."""
    valid_chars = set(string.ascii_letters + string.digits + string.whitespace)
    cleaned_title = ''.join(char if char in valid_chars else '' for char in title)
    cleaned_title = cleaned_title.replace(' ', '')  # Replace spaces with empty string
    return cleaned_title.strip()

def make_path_exist(directory):
    """Create a directory if it doesn't exist."""
    path = os.path.join(os.getcwd(), directory)
    if not os.path.exists(path):
        os.makedirs(path)
        logging.info(f"Created directory: {path}")

def get_conversation_messages(conversation):
    """Extract messages from a conversation."""
    messages = []
    current_node = conversation.get('current_node')
    while current_node:
        node = conversation['mapping'][current_node]
        message = node.get('message')
        if (message and message.get('content') and 
            message['content'].get('content_type') == 'text' and
            len(message['content'].get('parts', [])) > 0 and 
            len(message['content']['parts'][0]) > 0 and
            (message['author']['role'] != 'system' or 
             message.get('metadata', {}).get('is_user_system_message'))):
            
            author = message['author']['role']
            if author == 'assistant':
                author = 'ChatGPT'
            elif author == 'system' and message['metadata'].get('is_user_system_message'):
                author = 'Custom user info'
            
            messages.append({'author': author, 'text': message['content']['parts'][0]})
        
        current_node = node.get('parent')
    
    return messages[::-1]  # Reverse to get chronological order

def get_conversation_result(json_data):
    """Format conversation data as a string."""
    result_str = ""
    for conversation in json_data:
        title = conversation.get('title', '')
        messages = get_conversation_messages(conversation)

      result_str += title + '\n'
        for message in messages:
            result_str += message['author'] + '\n' + message['text'] + '\n'
        result_str += '\n'

  return result_str

def convert_to_html(json_file, html_output_file):
    """Convert JSON conversation to HTML format."""
    with open(json_file, 'r', encoding='utf-8') as file:
        json_data = json.load(file)

  result_str = get_conversation_result(json_data)

  with open(html_output_file, "w", encoding='utf-8') as html_output:
        result_html = result_str.replace("/n", "XXXXXXX\n")
        result_html = result_html.replace("<", "&lt;")
        result_html = result_html.replace(">", "&gt;")
        for line in result_html.split("XXXXXXX"):
            line = line.replace("\n", "<br />\n")
            html_output.write(line)
    
    logging.info(f"Converted {json_file} to HTML: {html_output_file}")

def convert_to_txt(json_file, txt_output_file):
    """Convert JSON conversation to plain text format."""
    with open(json_file, 'r', encoding='utf-8') as file:
        json_data = json.load(file)

  result_str = get_conversation_result(json_data)

  with open(txt_output_file, "w", encoding='utf-8') as txt_output:
        result_txt = result_str.replace("/n", "XXXXXXX\n")
        for line in result_txt.split("XXXXXXX"):
            txt_output.write(line)
    
    logging.info(f"Converted {json_file} to TXT: {txt_output_file}")

def split_and_save_and_convert(conversations_file):
    """Split conversations file into individual files and convert to different formats."""
    directory1 = 'CHATGPT/JSON'
    make_path_exist(directory1)
    directory2 = 'CHATGPT/HTML'
    make_path_exist(directory2)
    directory3 = 'CHATGPT/TEXT'
    make_path_exist(directory3)
    
    try:
        with open(conversations_file, 'r', encoding='utf-8') as file:
            data = json.load(file)

      logging.info(f"Processing {len(data)} conversations from {conversations_file}")
        
        for conversation in data:
            title = conversation.get('title', 'Unknown_Title')
            title_with_underscores = clean_title(title)
            chapter_filename = f"{title_with_underscores}.json"
            chapter_filepath = os.path.join(directory1, chapter_filename)
            
            logging.info(f"Saving data for conversation '{title}' to {chapter_filepath}")
            
            with open(chapter_filepath, 'w', encoding='utf-8') as chapter_file:
                json.dump([conversation], chapter_file, indent=2)

          # Convert JSON to HTML
            html_output_file = os.path.join(directory2, f"{title_with_underscores}.html")
            convert_to_html(chapter_filepath, html_output_file)

          # Convert JSON to TXT
            txt_output_file = os.path.join(directory3, f"{title_with_underscores}.txt")
            convert_to_txt(chapter_filepath, txt_output_file)

  except FileNotFoundError:
        logging.error(f"File not found: {conversations_file}")
    except json.JSONDecodeError:
        logging.error(f"Error decoding JSON in file: {conversations_file}")
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")

def calculate_hash(file_path):
    """Calculate SHA-256 hash of a file."""
    sha256 = hashlib.sha256()
    with open(file_path, 'rb') as file:
        while chunk := file.read(8192):  # Read in 8KB chunks
            sha256.update(chunk)
    return sha256.hexdigest()

def insert_file(db_path, filename, content, text_content, hash_value, file_format):
    """Insert a file into the database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO files (filename, content, text_content, hash_value, format) VALUES (?, ?, ?, ?, ?)',
                  (filename, content, text_content, hash_value, file_format))
    conn.commit()
    conn.close()
    logging.info(f"Inserted file into database: {filename}")

def insert_text_files(directory, db_path):
    """Insert text files from a directory into the database."""
    for filename in os.listdir(directory):
        if filename.endswith('.txt'):
            file_path = os.path.join(directory, filename)
            with open(file_path, 'rb') as file:
                logging.info(f"Processing file: {file_path}")
                file_content = file.read()

          text_content = file_content.decode('utf-8', errors='ignore')
            hash_value = calculate_hash(file_path)
            insert_file(db_path, filename, file_content, text_content, hash_value, 'txt')
            logging.info(f"Inserted: {filename}")

def connect_to_database(database_name):
    """Connect to the SQLite database."""
    try:
        conn = sqlite3.connect(database_name)
        logging.info(f"Connected to the database: {database_name}")
        return conn
    except Exception as e:
        logging.error(f"Failed to connect to the database: {e}")
        return None

def create_table(conn):
    """Create the dialogue table in the database."""
    try:
        if conn:
            c = conn.cursor()
            c.execute('''CREATE TABLE IF NOT EXISTS dialogue (
                id INTEGER PRIMARY KEY,
                user_ChatGPT_PAIR TEXT,
                user_ChatGPT_PAIRb BLOB
            )''')
            conn.commit()
            logging.info("Table 'dialogue' created successfully.")
    except Exception as e:
        logging.error(f"Failed to create table 'dialogue': {e}")

def insert_dialogue(conn, dialogue_data):
    """Insert dialogue data into the database."""
    try:
        if conn:
            c = conn.cursor()
            c.execute("INSERT INTO dialogue (user_ChatGPT_PAIR, user_ChatGPT_PAIRb) VALUES (?,?)", 
                     (dialogue_data, dialogue_data.encode('utf-8')))
            conn.commit()
            logging.debug("Dialogue inserted into the database successfully.")
    except Exception as e:
        logging.error(f"Failed to insert dialogue into the database: {e}")

def setup_files_database(db_path):
    """Set up the files database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

  # Create a table to store file information
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS files (
        id INTEGER PRIMARY KEY,
        filename TEXT NOT NULL,
        content BLOB NOT NULL,
        text_content TEXT NOT NULL,
        hash_value TEXT NOT NULL,
        format TEXT NOT NULL
    )
    ''')

  # Commit changes and close the connection
    conn.commit()
    conn.close()
    logging.info(f"Created database: {db_path}")

def process_conversations_to_dialogue_db(input_file, output_file, db_name):
    """Process conversations file to dialogue database."""
    # First convert the JSON to text
    convert_to_txt(input_file, output_file)
    
    # Then process the text file for the dialogue database
    with open(output_file, "r") as data:
        lines = data.read()
    
    with open("conversations.txt", "w") as insert:
        line = lines.replace("user\n", "CHAT_DIALOGUEuser\n")
        insert.write(line)
    
    # Read the file and insert dialogue into the database
    try:
        with open("conversations.txt", "r") as file:
            file_contents = file.read()
            dialogue_parts = file_contents.split("CHAT_DIALOGUE")
            
            conn = connect_to_database(db_name)
            if conn:
                create_table(conn)
                for i, dialogue_part in enumerate(dialogue_parts):
                    if dialogue_part.strip():  # Skip empty parts
                        insert_dialogue(conn, dialogue_part.strip())
                        if i % 10 == 0:  # Print progress indicator every 10 entries
                            print(".", end="-")
                conn.close()
                print("\nDialogue processing completed.")
    except Exception as e:
        logging.error(f"An error occurred while reading or processing the file: {e}")

def main():
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("chatgpt_processor.log"),
            logging.StreamHandler()
        ]
    )
    
    # Create main CHATGPT directory
    make_path_exist('CHATGPT')
    
    # Set up databases
    files_db_path = 'CHATGPT_files.db'
    dialogue_db_path = 'dialogueEXP2.db'
    setup_files_database(files_db_path)
    
    # Define input and output files
    conversations_file_path = 'CHATGPT/conversations.json'
    temp_txt_output = "conversations_2_text.txt"
    
    # Check if the conversations.json file exists
    if not os.path.exists(conversations_file_path):
        logging.warning(f"The file {conversations_file_path} does not exist. Please place your ChatGPT dataset in the CHATGPT directory.")
        logging.info("You may need to unzip your ChatGPT dataset first.")
        return
    
    # Process the conversations
    logging.info("Starting to process conversations...")
    split_and_save_and_convert(conversations_file_path)
    
    # Insert text files into the database
    logging.info("Inserting text files into the database...")
    input_folder = 'CHATGPT/TEXT'
    insert_text_files(input_folder, files_db_path)
    
    # Process conversations to dialogue database
    logging.info("Processing conversations to dialogue database...")
    process_conversations_to_dialogue_db(conversations_file_path, temp_txt_output, dialogue_db_path)
    
    logging.info("All processing completed successfully!")

if __name__ == "__main__":
    main()

================
File: chatgpt_summarizer.py
================
#!/usr/bin/env python3
"""
ChatGPT Conversation Summarizer

This script connects to your ChatGPT databases and generates summaries for each conversation
using basic NLP techniques. It creates a new database of summaries that can be viewed or
exported.

Usage:
    python chatgpt_summarizer.py [--export FORMAT]
    
    FORMAT options:
        txt   - Export to individual text files (default)
        csv   - Export to a single CSV file
        json  - Export to a single JSON file
        html  - Export to an HTML report
"""

import sqlite3
import os
import re
import argparse
import json
import time
from datetime import datetime
import nltk
from nltk.tokenize import sent_tokenize
import ssl

# Directory for outputs
SUMMARY_DIR = 'conversation_summaries'
os.makedirs(SUMMARY_DIR, exist_ok=True)

# Database for storing summaries
SUMMARY_DB = 'summaries.db'

def setup_nltk():
    """Set up NLTK resources safely"""
    try:
        # Try to create an unverified SSL context to download NLTK data
        try:
            _create_unverified_https_context = ssl._create_unverified_context
        except AttributeError:
            pass
        else:
            ssl._create_default_https_context = _create_unverified_https_context
        
        # Download necessary NLTK data
        nltk.download('punkt', quiet=True)
    except Exception as e:
        print(f"Warning: NLTK setup failed. Falling back to simpler summarization. ({e})")

def get_db_connection(db_path):
    """Create a database connection to the SQLite database"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def create_summary_db():
    """Create a database to store conversation summaries"""
    conn = sqlite3.connect(SUMMARY_DB)
    c = conn.cursor()
    
    # Create table for summaries
    c.execute('''
        CREATE TABLE IF NOT EXISTS summaries (
            id INTEGER PRIMARY KEY,
            source TEXT NOT NULL,
            source_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            summary TEXT NOT NULL,
            full_text TEXT NOT NULL,
            word_count INTEGER NOT NULL,
            timestamp TEXT NOT NULL
        )
    ''')
    
    conn.commit()
    conn.close()

def extract_sentences(text, max_sentences=3):
    """Extract the most important sentences from text"""
    # Basic extraction - first few sentences
    try:
        sentences = sent_tokenize(text)
        return " ".join(sentences[:max_sentences])
    except:
        # Fallback method if sentence tokenization fails
        first_period = text.find('.')
        if first_period > 0:
            return text[:first_period+1]
        return text[:100] + "..." if len(text) > 100 else text

def summarize_conversation(text, max_length=200):
    """Create a simple summary of the conversation"""
    # Remove user/ChatGPT labels and clean up text
    clean_text = re.sub(r'(?:^|\n)(?:user|ChatGPT)\n', ' ', text, flags=re.IGNORECASE)
    clean_text = re.sub(r'\s+', ' ', clean_text).strip()
    
    # Extract key sentences from the beginning
    lead_summary = extract_sentences(clean_text)
    
    # Truncate if too long
    if len(lead_summary) > max_length:
        lead_summary = lead_summary[:max_length] + "..."
    
    return lead_summary

def get_conversation_title(text, max_length=50):
    """Extract or generate a title for the conversation"""
    # Try to get the first line
    first_line = text.split('\n', 1)[0].strip()
    
    # Remove user/ChatGPT prefixes if present
    first_line = re.sub(r'^(?:user|ChatGPT)\s*', '', first_line, flags=re.IGNORECASE)
    
    # Truncate if too long
    if len(first_line) > max_length:
        first_line = first_line[:max_length] + "..."
    
    return first_line if first_line else "Untitled Conversation"

def word_count(text):
    """Count words in text"""
    return len(re.findall(r'\b\w+\b', text))

def process_files_conversations():
    """Process and summarize conversations from the files database"""
    print("Processing conversations from CHATGPT_files.db...")
    try:
        conn = get_db_connection('CHATGPT_files.db')
        cursor = conn.execute("SELECT id, filename, text_content FROM files")
        
        summaries = []
        for row in cursor:
            conversation_id = row['id']
            filename = row['filename']
            text = row['text_content']
            
            # Generate summary
            summary = summarize_conversation(text)
            # Use filename as title, or generate one if needed
            title = filename.replace('.txt', '') if filename else get_conversation_title(text)
            
            summaries.append({
                'source': 'files',
                'source_id': conversation_id,
                'title': title,
                'summary': summary,
                'full_text': text,
                'word_count': word_count(text),
                'timestamp': datetime.now().isoformat()
            })
            
            print(f"  Processed: {title}")
        
        conn.close()
        return summaries
    except Exception as e:
        print(f"Error processing files conversations: {e}")
        return []

def process_dialogue_conversations():
    """Process and summarize conversations from the dialogue database"""
    print("Processing conversations from dialogueEXP2.db...")
    try:
        conn = get_db_connection('dialogueEXP2.db')
        cursor = conn.execute("SELECT id, user_ChatGPT_PAIR FROM dialogue")
        
        summaries = []
        for row in cursor:
            conversation_id = row['id']
            text = row['user_ChatGPT_PAIR']
            
            # Generate summary
            summary = summarize_conversation(text)
            title = get_conversation_title(text)
            
            summaries.append({
                'source': 'dialogue',
                'source_id': conversation_id,
                'title': title,
                'summary': summary,
                'full_text': text,
                'word_count': word_count(text),
                'timestamp': datetime.now().isoformat()
            })
            
            print(f"  Processed: {title}")
        
        conn.close()
        return summaries
    except Exception as e:
        print(f"Error processing dialogue conversations: {e}")
        return []

def save_summaries(summaries):
    """Save summaries to the database"""
    if not summaries:
        print("No summaries to save.")
        return
    
    conn = sqlite3.connect(SUMMARY_DB)
    c = conn.cursor()
    
    for summary in summaries:
        c.execute('''
            INSERT INTO summaries 
            (source, source_id, title, summary, full_text, word_count, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            summary['source'],
            summary['source_id'],
            summary['title'],
            summary['summary'],
            summary['full_text'],
            summary['word_count'],
            summary['timestamp']
        ))
    
    conn.commit()
    conn.close()
    
    print(f"Saved {len(summaries)} summaries to {SUMMARY_DB}")

def export_to_txt(summaries):
    """Export summaries to individual text files"""
    txt_dir = os.path.join(SUMMARY_DIR, 'txt')
    os.makedirs(txt_dir, exist_ok=True)
    
    for i, summary in enumerate(summaries):
        # Create safe filename
        safe_title = re.sub(r'[^\w\s-]', '', summary['title']).strip().replace(' ', '_')
        filename = f"{i+1:04d}_{safe_title[:30]}.txt"
        filepath = os.path.join(txt_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"Title: {summary['title']}\n")
            f.write(f"Source: {summary['source']} (ID: {summary['source_id']})\n")
            f.write(f"Word Count: {summary['word_count']}\n")
            f.write(f"Date: {summary['timestamp']}\n")
            f.write("\n" + "="*50 + "\n\n")
            f.write("SUMMARY:\n")
            f.write(summary['summary'])
            f.write("\n\n" + "="*50 + "\n\n")
            f.write("FULL CONVERSATION:\n")
            f.write(summary['full_text'])
    
    print(f"Exported {len(summaries)} summaries to text files in {txt_dir}")

def export_to_csv(summaries):
    """Export summaries to a CSV file"""
    csv_path = os.path.join(SUMMARY_DIR, 'summaries.csv')
    
    # Simple CSV export (without using pandas)
    with open(csv_path, 'w', encoding='utf-8') as f:
        # Write header
        f.write("id,source,source_id,title,summary,word_count,timestamp\n")
        
        # Write data
        for i, summary in enumerate(summaries):
            # Escape commas and quotes in text fields
            title = f'"{summary["title"].replace('"', '""')}"'
            summary_text = f'"{summary["summary"].replace('"', '""')}"'
            
            f.write(f"{i+1},{summary['source']},{summary['source_id']},{title},{summary_text},{summary['word_count']},{summary['timestamp']}\n")
    
    print(f"Exported summaries to CSV file: {csv_path}")

def export_to_json(summaries):
    """Export summaries to a JSON file"""
    json_path = os.path.join(SUMMARY_DIR, 'summaries.json')
    
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(summaries, f, indent=2)
    
    print(f"Exported summaries to JSON file: {json_path}")

def export_to_html(summaries):
    """Export summaries to an HTML report"""
    html_path = os.path.join(SUMMARY_DIR, 'summary_report.html')
    
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write('''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ChatGPT Conversation Summaries</title>
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; max-width: 1200px; margin: 0 auto; padding: 20px; }
        header { text-align: center; margin-bottom: 30px; }
        .summary-card { border: 1px solid #ddd; border-radius: 5px; padding: 15px; margin-bottom: 20px; }
        .summary-title { font-size: 1.2em; font-weight: bold; margin-bottom: 10px; }
        .summary-meta { color: #666; font-size: 0.9em; margin-bottom: 10px; }
        .summary-text { background-color: #f9f9f9; padding: 10px; border-radius: 5px; margin-bottom: 15px; }
        .toggle-full { cursor: pointer; color: blue; text-decoration: underline; }
        .full-text { display: none; white-space: pre-wrap; background-color: #f5f5f5; padding: 10px; border-radius: 5px; margin-top: 10px; }
        .search-box { margin-bottom: 20px; padding: 10px; }
        #search-input { width: 100%; padding: 8px; font-size: 16px; }
        .highlight { background-color: yellow; }
    </style>
</head>
<body>
    <header>
        <h1>ChatGPT Conversation Summaries</h1>
        <p>Generated on ''' + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + '''</p>
        <div class="search-box">
            <input type="text" id="search-input" placeholder="Search in summaries..." onkeyup="searchSummaries()">
        </div>
    </header>
    <main>''')
        
        for i, summary in enumerate(summaries):
            f.write(f'''
        <div class="summary-card" id="summary-{i+1}">
            <div class="summary-title">{summary['title']}</div>
            <div class="summary-meta">
                Source: {summary['source']} (ID: {summary['source_id']}) | 
                Word Count: {summary['word_count']} | 
                Date: {summary['timestamp']}
            </div>
            <div class="summary-text">{summary['summary']}</div>
            <div class="toggle-full" onclick="toggleFullText('full-{i+1}')">Show full conversation</div>
            <div class="full-text" id="full-{i+1}">{summary['full_text']}</div>
        </div>''')
        
        f.write('''
    </main>
    <script>
        function toggleFullText(id) {
            const element = document.getElementById(id);
            const isHidden = element.style.display === 'none' || element.style.display === '';
            element.style.display = isHidden ? 'block' : 'none';
            
            const toggleElement = element.previousElementSibling;
            toggleElement.textContent = isHidden ? 'Hide full conversation' : 'Show full conversation';
        }
        
        function searchSummaries() {
            const searchText = document.getElementById('search-input').value.toLowerCase();
            const summaryCards = document.getElementsByClassName('summary-card');
            
            for (let i = 0; i < summaryCards.length; i++) {
                const card = summaryCards[i];
                const title = card.getElementsByClassName('summary-title')[0].textContent.toLowerCase();
                const summary = card.getElementsByClassName('summary-text')[0].textContent.toLowerCase();
                const fullText = card.getElementsByClassName('full-text')[0].textContent.toLowerCase();
                
                if (title.includes(searchText) || summary.includes(searchText) || fullText.includes(searchText)) {
                    card.style.display = '';
                } else {
                    card.style.display = 'none';
                }
            }
        }
    </script>
</body>
</html>''')
    
    print(f"Exported summaries to HTML report: {html_path}")
    return html_path

def load_summaries_from_db():
    """Load summaries from the database"""
    try:
        conn = sqlite3.connect(SUMMARY_DB)
        conn.row_factory = sqlite3.Row
        cursor = conn.execute("SELECT * FROM summaries ORDER BY id")
        
        summaries = []
        for row in cursor:
            summaries.append({
                'source': row['source'],
                'source_id': row['source_id'],
                'title': row['title'],
                'summary': row['summary'],
                'full_text': row['full_text'],
                'word_count': row['word_count'],
                'timestamp': row['timestamp']
            })
        
        conn.close()
        return summaries
    except Exception as e:
        print(f"Error loading summaries from DB: {e}")
        return []

def main():
    parser = argparse.ArgumentParser(description='Generate and export summaries of ChatGPT conversations')
    parser.add_argument('--export', choices=['txt', 'csv', 'json', 'html'], default='txt',
                        help='Export format (default: txt)')
    args = parser.parse_args()
    
    print("ChatGPT Conversation Summarizer")
    print("=" * 40)
    
    # Setup NLTK for better summarization
    setup_nltk()
    
    # Create the summary database
    create_summary_db()
    
    # Process conversations from both databases
    all_summaries = []
    all_summaries.extend(process_files_conversations())
    all_summaries.extend(process_dialogue_conversations())
    
    # Save summaries to database
    save_summaries(all_summaries)
    
    # Load all summaries (including any previously saved ones)
    all_summaries = load_summaries_from_db()
    
    # Export based on format
    if args.export == 'txt':
        export_to_txt(all_summaries)
    elif args.export == 'csv':
        export_to_csv(all_summaries)
    elif args.export == 'json':
        export_to_json(all_summaries)
    elif args.export == 'html':
        html_path = export_to_html(all_summaries)
        # Try to open the HTML file in a browser
        try:
            import webbrowser
            webbrowser.open('file://' + os.path.abspath(html_path))
        except:
            pass
    
    print("\nSummary generation complete!")
    print(f"Processed {len(all_summaries)} conversations.")
    print(f"Summaries are stored in the database: {SUMMARY_DB}")
    print(f"Exports are available in: {SUMMARY_DIR}")

if __name__ == "__main__":
    main()

================
File: DEVELOPER_HANDOVER.md
================
# Developer Handover Report: ChatGPT Data Processor Project

## Executive Summary

This project consists of a suite of tools designed to process, analyze, and visualize ChatGPT conversation data, with a specific focus on supporting neurodivergent quantitative self-analysis. The system extracts insights from ChatGPT conversation history, processes it into structured formats, and provides various visualization and analysis capabilities.

The project is currently at the planning and early implementation stage, with core components developed and an extensive roadmap for enhanced functionality established.

## Project Overview

### Current Repository Structure

```
/chatgpt_data_processor/
├── chatgpt_dashboard.py         # Web dashboard for exploration and visualization
├── chatgpt_data_analyzer.py     # Data analysis tool with visualization capabilities
├── chatgpt_full_text_indexer.py # Full-text search indexing tool
├── chatgpt_processor.py         # Main data processing script
├── chatgpt_summarizer.py        # Conversation summarization tool
├── simple_chatgpt_explorer.py   # Simple search/exploration tool
├── requirements.txt             # Project dependencies
├── README.md                    # Project documentation
├── README_dashboard.md          # Dashboard-specific documentation
├── CHATGPT/                     # Directory containing source data
├── explorer_html/               # Generated HTML for explorer
├── static/                      # Static assets for web interfaces
└── templates/                   # HTML templates for web interfaces
```

### Core Components and Status

#### 1. Data Storage and Access
- **Implemented**: SQLite database architecture (CHATGPT_files.db and dialogueEXP2.db)
- **Implemented**: Basic data retrieval and search functions
- **Planned**: Enhanced database schema for advanced metrics and pattern tracking

#### 2. Data Processing Tools
- **Implemented**: Basic conversation extraction from ChatGPT JSON exports
- **Implemented**: Markdown conversion for Obsidian knowledge base integration
- **Planned**: Enhanced metadata extraction for neurodivergent-specific markers

#### 3. Search and Exploration
- **Implemented**: Simple text-based search interface (simple_chatgpt_explorer.py)
- **Implemented**: Full-text search indexing with SQLite FTS5 (chatgpt_full_text_indexer.py)
- **Planned**: Semantic search using embeddings

#### 4. Analysis and Visualization
- **Implemented**: Basic conversation analysis (chatgpt_data_analyzer.py)
- **Implemented**: Word cloud generation and basic statistics
- **Implemented**: Interactive web dashboard (chatgpt_dashboard.py)
- **Planned**: Advanced NLP analysis with topic modeling and sentiment analysis

#### 5. Summarization
- **Implemented**: Basic conversation summarization (chatgpt_summarizer.py)
- **Implemented**: Multiple export formats (text, HTML, CSV, JSON)
- **Planned**: Enhanced summarization with advanced NLP

#### 6. External Notebooks
- **Prototype**: ChatGPT JSON to Markdown converter (Untitled15.ipynb)
- **Prototype**: ChatGPT JSON data loader and parser (Untitled16.ipynb)
- **Prototype**: Advanced analysis with embeddings and clustering (Untitled20.ipynb)

## Technical Infrastructure

### Data Sources
- ChatGPT conversation JSON exports (`conversations.json`)
- SQLite databases:
  - `CHATGPT_files.db`: Contains text files from conversations
  - `dialogueEXP2.db`: Contains dialogue exchanges
  - `chatgpt_search_index.db`: Full-text search index

### Current Dependencies
```
pandas>=1.0.0
matplotlib>=3.0.0
seaborn>=0.11.0
requests>=2.25.0
numpy>=1.19.0
scikit-learn>=0.24.0
```

### Planned Additional Dependencies
```
transformers>=4.15.0
sentence-transformers>=2.2.0
nltk>=3.6.0
spacy>=3.2.0
pytorch>=1.10.0
plotly>=5.5.0
dash>=2.0.0
```

## Development Roadmap

The project has an extensive planned roadmap focused on creating neurodivergent-friendly quantitative self-analysis tools. Key planned features include:

### 1. Enhanced Core Infrastructure
- Unified JSON parser for ChatGPT's complex nested structure
- Advanced metadata extraction
- Flexible database schema for all metrics and patterns
- Comprehensive NLP pipeline

### 2. Pattern Recognition Systems
- Interest constellation visualization
- Cognitive state tracking
- Emotional regulation insights
- Communication pattern analysis

### 3. Executive Function Tools
- Task extraction and management
- Pattern-based planning
- Insight recycling
- Executive function dashboard

### 4. Multi-sensory Data Experience
- Neural-style visualizations
- Data sonification
- Haptic feedback systems
- Integrated multi-sensory experience

### 5. Advanced Integration Features
- Personal knowledge twin
- Broader quantitative self integration
- Advanced pattern library
- System unification

## User-Centered Design Focus

This project is specifically designed for neurodivergent users doing quantitative self-analysis, with features focused on:

1. **Pattern Recognition**: Enhanced visualization of temporal, topical, and interaction patterns
2. **Cognitive Load Analysis**: Tracking complexity and focus patterns
3. **Special Interest Tracking**: Visualizing evolution and connections between interests
4. **Executive Function Support**: Tools for task extraction and planning
5. **Multi-sensory Data Exploration**: Visual, auditory, and haptic data representations

## Getting Started for New Developers

### Initial Setup

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Familiarize yourself with the SQLite database structure
4. Run the simple explorer: `python simple_chatgpt_explorer.py`

### Development Environment

- Python 3.8+ recommended
- VSCode or similar IDE with Python support
- SQLite browser for database inspection

### Key Files to Review First

1. `README.md` - Overview of the project
2. `simple_chatgpt_explorer.py` - Simple but complete tool showing basic functionality
3. `chatgpt_full_text_indexer.py` - Shows the search indexing approach
4. Jupyter notebooks in the Downloads directory:
   - `Untitled15.ipynb` - ChatGPT JSON to Markdown converter
   - `Untitled16.ipynb` - JSON parsing examples
   - `Untitled20.ipynb` - Advanced NLP analysis prototypes

## Next Implementation Priorities

1. **Core Infrastructure Enhancement**
   - Integrate notebook code into the main project
   - Enhance the database schema
   - Set up the NLP pipeline

2. **Improved Data Processing**
   - Create unified JSON parser
   - Implement enhanced metadata extraction
   - Develop flexible data processing pipeline

3. **Pattern Recognition Implementation**
   - Implement interest constellation visualization
   - Create cognitive state tracker
   - Develop emotional regulation insights

## Implementation Plan for Neurodivergent-Focused Features

### Phase 1: Core Framework Enhancement (1-2 weeks)
- Enhance database schema for emotional markers, topic classifications, and cognitive complexity metrics
- Create unified parser for ChatGPT conversation data
- Set up basic NLP pipeline for sentiment analysis and topic modeling

### Phase 2: Pattern Recognition Systems (2-3 weeks)
- Implement temporal pattern analysis
- Build special interest tracker with visualization
- Develop interaction pattern analysis

### Phase 3: Executive Function Tools (2-3 weeks)
- Create task extraction system
- Implement pattern-based planning assistant
- Build insight recycler

### Phase 4: Multi-sensory Data Exploration (3-4 weeks)
- Develop enhanced visualization framework
- Create data sonification engine
- Implement alternate access methods

### Phase 5: Integration and Refinement (2-3 weeks)
- Create system integration
- Build neurodivergent-friendly documentation
- Develop pattern library

## Wildcard Features

The project includes several creative "wildcard" ideas specifically designed for neurodivergent users:

1. **Neural-Style Topic Maps**: Artistic visualization of conversation topics
2. **Chronosynth**: Time-based visualization combining sound and color
3. **Hyperfocus Detector**: Identify conversation patterns suggesting hyperfocus
4. **Interest Gravity Wells**: Visualize special interests as attractors for conversation topics
5. **Emotional Weather Report**: Visualization of emotional patterns with forecasting
6. **Conceptual Leap Detector**: Identify moments of unusual conceptual connections
7. **Social Battery Tracker**: Estimate social energy expenditure over time
8. **Multi-sensory Data Explorer**: VR/AR interface for exploring data using multiple senses

## Contribution Guidelines

1. Follow the existing coding style and documentation patterns
2. Add comprehensive docstrings and comments, especially for complex algorithms
3. Create modular, reusable components
4. Include appropriate error handling for neurodivergent-friendly feedback
5. Design with accessibility and sensory considerations in mind

## Contact Information

For questions about project history or design decisions, please contact the project owner.

---

This report represents the current status as of March 15, 2025, and outlines the development plans for the ChatGPT Data Processor project.

================
File: import os.py
================
import sqlite3
import os
import shutil
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import requests
import json
import time
import numpy as np
from sklearn.manifold import TSNE  # Using TSNE instead of UMAP for dimensionality reduction

# Database paths
DB_PATH = "dialogueEXP2.db"
FILES_DB = "CHATGPT_files.db"

def get_conversations_from_db():
    """Extract conversations from the database"""
    conversations = []
    conversation_ids = []
    
    # Connect to dialogueEXP2.db
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Query based on actual database schema
        cursor.execute("SELECT id, user_ChatGPT_PAIR FROM dialogue")
        
        for row in cursor.fetchall():
            conversation_id, text = row
            if text and text.strip():
                conversations.append(text)
                conversation_ids.append(f"dialogue_{conversation_id}")
        
        conn.close()
        print(f"Extracted {len(conversations)} conversations from {DB_PATH}")
    except Exception as e:
        print(f"Error accessing {DB_PATH}: {e}")
    
    # Also get conversations from CHATGPT_files.db
    try:
        conn = sqlite3.connect(FILES_DB)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, filename, text_content FROM files")
        
        for row in cursor.fetchall():
            file_id, filename, text = row
            if text and text.strip():
                conversations.append(text)
                conversation_ids.append(f"file_{filename}")
        
        conn.close()
        print(f"Extracted additional conversations from {FILES_DB}")
    except Exception as e:
        print(f"Error accessing {FILES_DB}: {e}")
    
    return conversations, conversation_ids

# Hugging Face Inference API configuration
HF_API_KEY = ""  # Add your Hugging Face API key here
HF_API_URL = "https://api-inference.huggingface.co/models/"

# Model endpoints
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
SUMMARIZER_MODEL = "facebook/bart-large-cnn"
SENTIMENT_MODEL = "nlptown/bert-base-multilingual-uncased-sentiment"
NER_MODEL = "dbmdz/bert-large-cased-finetuned-conll03-english"

print("Setting up Hugging Face Inference API access...")

def query_huggingface_api(model_name, payload, api_key=HF_API_KEY, max_retries=3, retry_delay=1):
    """Send a request to the Hugging Face Inference API with retry logic"""
    headers = {"Authorization": f"Bearer {api_key}"}
    api_url = f"{HF_API_URL}{model_name}"
    
    for attempt in range(max_retries):
        try:
            response = requests.post(api_url, headers=headers, json=payload)
            
            # Check if the model is still loading
            if response.status_code == 503 and "loading" in response.text.lower():
                print(f"Model {model_name} is loading. Waiting {retry_delay} seconds...")
                time.sleep(retry_delay)
                retry_delay *= 2  # Exponential backoff
                continue
                
            # Check for other errors
            if response.status_code != 200:
                print(f"Error {response.status_code}: {response.text}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                return None
                
            return response.json()
            
        except Exception as e:
            print(f"Request error: {e}")
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                return None
    
    return None

# Test API connection
print("Testing Hugging Face API connection...")
test_result = query_huggingface_api(SENTIMENT_MODEL, {"inputs": "Hello world"})
if test_result:
    print("Hugging Face API connection successful!")
else:
    print("WARNING: Could not connect to Hugging Face API. Please check your API key and internet connection.")
    print("Continuing with limited functionality...")

# Extract conversations from database
print("Extracting conversations from database...")
conversation_texts, conversation_ids = get_conversations_from_db()
print(f"Found {len(conversation_texts)} conversations")

# Initialize lists for analysis results
conversation_embeddings = []
conversation_summaries = []
sentiment_results = []
named_entities = []

# Process each conversation
print("Processing conversations with Hugging Face Inference API...")
for i, text in enumerate(conversation_texts):
    if i % 5 == 0:  # Update more frequently since API calls might be slower
        print(f"Processing conversation {i+1}/{len(conversation_texts)}")
    
    # Truncate text for API calls if too long
    text_for_summary = text[:1024] if len(text) > 1024 else text  # Limit text length for summarization
    text_for_analysis = text[:512] if len(text) > 512 else text  # Limit text length for other analyses
    
    # Generate embeddings via API
    try:
        embedding_result = query_huggingface_api(EMBEDDING_MODEL, {"inputs": text})
        if embedding_result:
            conversation_embeddings.append(embedding_result)
        else:
            # Fallback: Use random vector as placeholder
            print(f"Warning: Using random embedding for conversation {i+1}")
            random_embedding = np.random.rand(384)  # MiniLM-L6-v2 has 384 dimensions
            conversation_embeddings.append(random_embedding)
    except Exception as e:
        print(f"Error generating embedding: {e}")
        random_embedding = np.random.rand(384)
        conversation_embeddings.append(random_embedding)
    
    # Add delay between API calls to avoid rate limiting
    time.sleep(0.5)
    
    # AI-Generated Summaries via API
    try:
        summary_result = query_huggingface_api(SUMMARIZER_MODEL, {
            "inputs": text_for_summary,
            "parameters": {"max_length": 150, "min_length": 50, "do_sample": False}
        })
        if summary_result and isinstance(summary_result, list) and len(summary_result) > 0:
            conversation_summaries.append(summary_result[0].get('summary_text', 'Summary unavailable'))
        else:
            # Fallback: Use first few sentences as summary
            fallback_summary = text_for_summary.split('. ')[0:2]
            conversation_summaries.append('. '.join(fallback_summary) + '.')
    except Exception as e:
        print(f"Error generating summary: {e}")
        fallback_summary = text_for_summary.split('. ')[0:2]
        conversation_summaries.append('. '.join(fallback_summary) + '.')
    
    # Add delay between API calls
    time.sleep(0.5)
    
    # Sentiment Analysis via API
    try:
        sentiment_result = query_huggingface_api(SENTIMENT_MODEL, {"inputs": text_for_analysis})
        if sentiment_result and isinstance(sentiment_result, list) and len(sentiment_result) > 0:
            sentiment_results.append(sentiment_result[0].get('label', 'Unknown'))
        else:
            sentiment_results.append("API Error")
    except Exception as e:
        print(f"Error analyzing sentiment: {e}")
        sentiment_results.append("Unknown")
    
    # Add delay between API calls
    time.sleep(0.5)
    
    # Named Entity Recognition via API
    try:
        ner_result = query_huggingface_api(NER_MODEL, {"inputs": text_for_analysis})
        if ner_result and isinstance(ner_result, list) and len(ner_result) > 0:
            # Extract entity words from the result
            entities = [entity.get('word', '') for entity in ner_result if 'word' in entity]
            named_entities.append(entities)
        else:
            named_entities.append([])
    except Exception as e:
        print(f"Error extracting entities: {e}")
        named_entities.append([])
        
    # Add delay between batches of API calls
    time.sleep(1.0)

# Create DataFrame with analysis results
print("Creating analysis dataframe...")
ai_analysis_df = pd.DataFrame({
    "ID": conversation_ids,
    "Summary": conversation_summaries,
    "Sentiment": sentiment_results,
    "Named Entities": named_entities
})

# Add embeddings to the DataFrame
embedding_df = pd.DataFrame(conversation_embeddings, index=conversation_ids)
for i in range(embedding_df.shape[1]):
    ai_analysis_df[f"embedding_{i}"] = embedding_df[i]

# Reduce dimensions for visualization using t-SNE instead of UMAP (lighter computation)
print("Reducing dimensions with t-SNE...")
embedding_array = np.array(conversation_embeddings)
# Handle potential NaN values
embedding_array = np.nan_to_num(embedding_array)
try:
    tsne = TSNE(n_components=2, random_state=42, perplexity=min(30, max(5, len(conversation_embeddings) // 10)))
    embedding_2d = tsne.fit_transform(embedding_array)
    
    # Simple clustering using KMeans from sklearn instead of HDBSCAN
    from sklearn.cluster import KMeans
    print("Clustering conversations with KMeans...")
    n_clusters = min(max(2, len(conversation_embeddings) // 10), 10)  # Between 2 and 10 clusters
    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
    clusters = kmeans.fit_predict(embedding_2d)
except Exception as e:
    print(f"Error in dimensionality reduction or clustering: {e}")
    # Fallback: Create random 2D points and assign random clusters
    embedding_2d = np.random.rand(len(conversation_embeddings), 2)
    clusters = np.random.randint(0, 5, len(conversation_embeddings))
ai_analysis_df['Cluster'] = clusters

# Save AI-powered analysis to CSV
ai_analysis_folder = "./ai_analysis"
os.makedirs(ai_analysis_folder, exist_ok=True)
ai_analysis_csv_path = os.path.join(ai_analysis_folder, "AI_Conversation_Insights.csv")
ai_analysis_df.to_csv(ai_analysis_csv_path, index=False)
print(f"Saved analysis results to {ai_analysis_csv_path}")

# Visualize Clusters
print("Generating visualization...")
plt.figure(figsize=(10, 6))
sns.scatterplot(x=embedding_2d[:, 0], y=embedding_2d[:, 1], hue=clusters, palette='viridis', legend='full')
plt.xlabel("UMAP Component 1")
plt.ylabel("UMAP Component 2")
plt.title("AI-Powered Conversation Clusters from Database")
plt.savefig(os.path.join(ai_analysis_folder, 'conversation_clusters.png'))

# Create a zip file with AI analysis
ai_zip_file_path = "./ai_analysis.zip"
shutil.make_archive(ai_zip_file_path.replace(".zip", ""), 'zip', ai_analysis_folder)
print(f"Created zip archive at {ai_zip_file_path}")

# Try to display dataframe if tools module is available
try:
    import tools
    tools.display_dataframe_to_user(name="AI-Powered Conversation Insights", dataframe=ai_analysis_df)
except ImportError:
    print("DataFrame preview:")
    print(ai_analysis_df[["ID", "Summary", "Sentiment", "Cluster"]].head())

print("Analysis complete!")

================
File: README_dashboard.md
================
# ChatGPT Conversation Dashboard

A web-based dashboard for exploring and analyzing your ChatGPT conversation data stored in SQLite databases.

## Features

- **Powerful Search**: Search through all your ChatGPT conversations across both database files
- **Conversation Viewer**: Read full conversations with a clean, user-friendly interface
- **Data Analytics**: 
  - Visual word cloud showing the most common terms in your conversations
  - Topic distribution chart based on conversation topics
  - Statistics about your conversation history

## How to Use

1. **Start the Dashboard**:
   ```
   python chatgpt_dashboard.py
   ```

2. **Access the Dashboard**:
   Open your web browser and go to: http://localhost:5000

3. **Search for Content**:
   - Enter keywords in the search box
   - Click on search results to view the full conversation
   - Search results include highlighted matches

4. **View Analytics**:
   - Click on the "Analytics" tab
   - See conversation statistics
   - Explore the word cloud of most common terms
   - Review the topic distribution chart

## Technical Details

This dashboard connects to two SQLite databases:
- `CHATGPT_files.db`: Contains text files from conversations
- `dialogueEXP2.db`: Contains dialogue exchanges

## Requirements

- Python 3.x
- Flask
- Pandas
- Matplotlib
- Wordcloud
- Bootstrap (loaded via CDN)
- Chart.js (loaded via CDN)

## Future Enhancements

Possible enhancements for this dashboard:
- Export functionality to download conversations
- Topic clustering using NLP techniques
- Sentiment analysis of conversations
- Timeline visualization of conversation history
- Custom tagging system for conversations

================
File: README.md
================
# ChatGPT Database Tools

A collection of tools to explore, search, analyze, and summarize your ChatGPT conversations stored in SQLite databases. This toolkit lets you extract insights and find information from your conversation history.

## Available Tools

This toolkit provides several ways to work with your conversation databases, ranging from simple to advanced:

### No-Dependencies Tools

These tools work with just the Python standard library - no external packages needed:

#### 1. Simple Explorer
```
python simple_chatgpt_explorer.py            # Terminal interface
python simple_chatgpt_explorer.py --serve    # Web interface
```
A lightweight search tool to browse through conversations in both databases. Provides both a command-line interface and a simple web server.

#### 2. Full-Text Indexer (New!)
```
python chatgpt_full_text_indexer.py          # Create index & interactive search
python chatgpt_full_text_indexer.py --search "machine learning"  # Search for term
python chatgpt_full_text_indexer.py --rebuild  # Rebuild index
```
Creates a powerful full-text search index using SQLite's FTS5 extension for lightning-fast searches. Supports advanced search syntax (prefix searches, proximity searches, etc.).

#### 3. Conversation Summarizer
```
python chatgpt_summarizer.py                # Generate summaries (text format)
python chatgpt_summarizer.py --export html  # Generate HTML report
```
Generates concise summaries of all conversations and supports multiple export formats (TXT, HTML, CSV, JSON).

### Advanced Tools (Require Dependencies)

These tools offer advanced visualizations and analytics but require additional Python packages:

#### 4. Web Dashboard
```
python chatgpt_dashboard.py
```
An interactive web dashboard with search, visualization, and analytics features.
*Requires:* Flask, pandas, matplotlib, wordcloud

#### 5. Data Analyzer
```
python chatgpt_data_analyzer.py
```
Generate in-depth analysis and visualizations of your conversation patterns.
*Requires:* pandas, matplotlib, numpy, wordcloud, nltk

## Getting Started

These tools work with two existing SQLite databases:
- `CHATGPT_files.db`: Contains text files from conversations
- `dialogueEXP2.db`: Contains dialogue exchanges

To begin, try the no-dependency tools first:

```bash
# Quick searching
python simple_chatgpt_explorer.py

# Full-text indexing (much faster searches)
python chatgpt_full_text_indexer.py

# Generate conversation summaries
python chatgpt_summarizer.py --export html
```

## Full-Text Search Features

The full-text indexer provides powerful search capabilities:

- **Basic searches**: Find words or phrases in your conversations
- **Boolean operators**: Use AND, OR, NOT for complex queries
- **Prefix searches**: Find words starting with a pattern (word*)
- **Proximity searches**: Find words near each other (NEAR)
- **Highlighting**: Matching terms are highlighted in results
- **Ranking**: Results are sorted by relevance

Examples:
```
# Search for conversations about machine learning
python chatgpt_full_text_indexer.py --search "machine learning"

# Find Python OR JavaScript discussions
python chatgpt_full_text_indexer.py --search "python OR javascript"

# Find AI discussions NOT related to Python
python chatgpt_full_text_indexer.py --search "ai NOT python"

# Find weather near forecast
python chatgpt_full_text_indexer.py --search "NEAR(weather,forecast)"
```

## Troubleshooting

If you encounter issues with the advanced tools, try:

1. Install the required dependencies:
   ```
   pip install flask pandas matplotlib wordcloud nltk
   ```

2. If you still have issues, use the no-dependency tools which work with just the Python standard library.

3. For `chatgpt_summarizer.py`, the NLTK dependency is optional - if not available, it will use a simpler summarization method.

## Future Enhancements

Possible future enhancements for this toolkit:
- Topic modeling to categorize conversations
- Sentiment analysis to track emotional tone
- Timeline visualization of conversation history
- Conversation export as PDF or ebook formats

================
File: requirements.txt
================
pandas>=1.0.0
matplotlib>=3.0.0
seaborn>=0.11.0
requests>=2.25.0
numpy>=1.19.0
scikit-learn>=0.24.0

================
File: simple_chatgpt_explorer.py
================
#!/usr/bin/env python3
"""
Simple ChatGPT Database Explorer

A lightweight tool to explore and search your ChatGPT conversations 
without requiring additional dependencies beyond the Python standard library.

Usage:
    python simple_chatgpt_explorer.py [--serve]
    
    --serve    Start a simple HTTP server to browse conversations in a web browser
"""

import sqlite3
import os
import re
import argparse
import json
import webbrowser
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading
import random
import string
from html import escape

# Constants
HTML_DIR = 'explorer_html'
PORT = 8000

def get_db_connection(db_path):
    """Create a database connection to the SQLite database"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def search_conversations(query, limit=100):
    """Search conversations in both databases"""
    results = []
    
    # Search in CHATGPT_files.db
    try:
        conn = get_db_connection('CHATGPT_files.db')
        file_results = conn.execute(
            "SELECT id, filename, substr(text_content, 1, 500) as content_preview FROM files "
            "WHERE text_content LIKE ? ORDER BY id LIMIT ?", 
            (f'%{query}%', limit)
        ).fetchall()
        
        for row in file_results:
            results.append({
                'id': row['id'],
                'source': 'files',
                'title': row['filename'],
                'preview': row['content_preview']
            })
        conn.close()
    except Exception as e:
        print(f"Error searching CHATGPT_files.db: {e}")
    
    # Search in dialogueEXP2.db
    try:
        conn = get_db_connection('dialogueEXP2.db')
        dialogue_results = conn.execute(
            "SELECT id, substr(user_ChatGPT_PAIR, 1, 500) as content_preview FROM dialogue "
            "WHERE user_ChatGPT_PAIR LIKE ? ORDER BY id LIMIT ?", 
            (f'%{query}%', limit)
        ).fetchall()
        
        for row in dialogue_results:
            preview = row['content_preview']
            # Extract a title from the first line of content
            title = preview.split('\n')[0] if '\n' in preview else preview[:50] + '...'
            
            results.append({
                'id': row['id'],
                'source': 'dialogue',
                'title': title,
                'preview': preview
            })
        conn.close()
    except Exception as e:
        print(f"Error searching dialogueEXP2.db: {e}")
    
    return results

def get_conversation(source, id):
    """Get a full conversation by ID and source"""
    if source == 'files':
        try:
            conn = get_db_connection('CHATGPT_files.db')
            result = conn.execute(
                "SELECT filename, text_content FROM files WHERE id = ?", (id,)
            ).fetchone()
            conn.close()
            
            if result:
                return {
                    'title': result['filename'],
                    'content': result['text_content']
                }
        except Exception as e:
            print(f"Error retrieving conversation from CHATGPT_files.db: {e}")
    
    elif source == 'dialogue':
        try:
            conn = get_db_connection('dialogueEXP2.db')
            result = conn.execute(
                "SELECT user_ChatGPT_PAIR FROM dialogue WHERE id = ?", (id,)
            ).fetchone()
            conn.close()
            
            if result:
                content = result['user_ChatGPT_PAIR']
                title = content.split('\n')[0] if '\n' in content else content[:50] + '...'
                return {
                    'title': title,
                    'content': content
                }
        except Exception as e:
            print(f"Error retrieving conversation from dialogueEXP2.db: {e}")
    
    return None

def count_conversations():
    """Count the total number of conversations in both databases"""
    total_count = 0
    
    try:
        conn = get_db_connection('CHATGPT_files.db')
        file_count = conn.execute("SELECT COUNT(*) as count FROM files").fetchone()['count']
        total_count += file_count
        conn.close()
    except Exception as e:
        print(f"Error counting conversations in CHATGPT_files.db: {e}")
    
    try:
        conn = get_db_connection('dialogueEXP2.db')
        dialogue_count = conn.execute("SELECT COUNT(*) as count FROM dialogue").fetchone()['count']
        total_count += dialogue_count
        conn.close()
    except Exception as e:
        print(f"Error counting conversations in dialogueEXP2.db: {e}")
    
    return total_count

def create_index_html():
    """Create the main HTML file for the web interface"""
    os.makedirs(HTML_DIR, exist_ok=True)
    
    with open(os.path.join(HTML_DIR, 'index.html'), 'w') as f:
        f.write('''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ChatGPT Database Explorer</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            max-width: 1200px;
            margin: 0 auto;
        }
        .container {
            display: flex;
            flex-direction: column;
            min-height: 100vh;
        }
        header {
            background-color: #f5f5f5;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 20px;
            text-align: center;
        }
        h1 {
            margin: 0;
            color: #333;
        }
        .search-container {
            margin-bottom: 20px;
        }
        .search-box {
            width: 70%;
            padding: 10px;
            font-size: 16px;
            border: 1px solid #ddd;
            border-radius: 4px;
        }
        .search-button {
            padding: 10px 20px;
            background-color: #4CAF50;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
        }
        .search-button:hover {
            background-color: #45a049;
        }
        .main-content {
            display: flex;
            flex: 1;
        }
        .results-panel {
            flex: 1;
            margin-right: 20px;
            overflow-y: auto;
            max-height: 70vh;
        }
        .detail-panel {
            flex: 2;
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 20px;
            overflow-y: auto;
            max-height: 70vh;
            white-space: pre-wrap;
        }
        .result-item {
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 10px;
            margin-bottom: 10px;
            cursor: pointer;
            transition: background-color 0.2s;
        }
        .result-item:hover {
            background-color: #f9f9f9;
        }
        .result-title {
            font-weight: bold;
            margin-bottom: 5px;
        }
        .result-preview {
            color: #666;
            overflow: hidden;
            text-overflow: ellipsis;
            display: -webkit-box;
            -webkit-line-clamp: 3;
            -webkit-box-orient: vertical;
        }
        .highlight {
            background-color: yellow;
            font-weight: bold;
        }
        .detail-title {
            font-size: 1.5em;
            margin-bottom: 10px;
            padding-bottom: 10px;
            border-bottom: 1px solid #ddd;
        }
        .detail-content {
            padding: 10px 0;
        }
        .loading {
            text-align: center;
            padding: 20px;
            font-style: italic;
            color: #666;
        }
        footer {
            margin-top: 20px;
            text-align: center;
            color: #666;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>ChatGPT Database Explorer</h1>
            <p>Search and explore your ChatGPT conversations</p>
        </header>
        
        <div class="search-container">
            <input type="text" id="searchBox" class="search-box" placeholder="Enter search term...">
            <button id="searchButton" class="search-button">Search</button>
        </div>
        
        <div class="main-content">
            <div class="results-panel" id="resultsPanel">
                <p>Enter a search term above to find conversations.</p>
            </div>
            
            <div class="detail-panel" id="detailPanel">
                <div class="detail-title" id="detailTitle">No conversation selected</div>
                <div class="detail-content" id="detailContent">
                    Select a conversation from the search results to view its contents.
                </div>
            </div>
        </div>
        
        <footer>
            <p>Simple ChatGPT Database Explorer | Generated on ''' + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + '''</p>
        </footer>
    </div>
    
    <script>
        document.getElementById('searchButton').addEventListener('click', performSearch);
        document.getElementById('searchBox').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                performSearch();
            }
        });
        
        function performSearch() {
            const searchTerm = document.getElementById('searchBox').value.trim();
            if (!searchTerm) return;
            
            const resultsPanel = document.getElementById('resultsPanel');
            resultsPanel.innerHTML = '<div class="loading">Searching...</div>';
            
            fetch(`/search?q=${encodeURIComponent(searchTerm)}`)
                .then(response => response.json())
                .then(data => {
                    displayResults(data.results, searchTerm);
                })
                .catch(error => {
                    resultsPanel.innerHTML = `<p>Error performing search: ${error}</p>`;
                });
        }
        
        function displayResults(results, searchTerm) {
            const resultsPanel = document.getElementById('resultsPanel');
            resultsPanel.innerHTML = '';
            
            if (results.length === 0) {
                resultsPanel.innerHTML = '<p>No results found.</p>';
                return;
            }
            
            for (const result of results) {
                const resultItem = document.createElement('div');
                resultItem.className = 'result-item';
                resultItem.innerHTML = `
                    <div class="result-title">${highlightText(result.title, searchTerm)}</div>
                    <div class="result-preview">${highlightText(result.preview, searchTerm)}</div>
                    <small>Source: ${result.source}, ID: ${result.id}</small>
                `;
                
                resultItem.addEventListener('click', function() {
                    loadConversation(result.source, result.id);
                });
                
                resultsPanel.appendChild(resultItem);
            }
        }
        
        function loadConversation(source, id) {
            const detailTitle = document.getElementById('detailTitle');
            const detailContent = document.getElementById('detailContent');
            
            detailTitle.textContent = 'Loading...';
            detailContent.textContent = '';
            
            fetch(`/conversation?source=${encodeURIComponent(source)}&id=${encodeURIComponent(id)}`)
                .then(response => response.json())
                .then(data => {
                    detailTitle.textContent = data.title;
                    detailContent.textContent = data.content;
                })
                .catch(error => {
                    detailTitle.textContent = 'Error';
                    detailContent.textContent = `Failed to load conversation: ${error}`;
                });
        }
        
        function highlightText(text, searchTerm) {
            if (!searchTerm || !text) return text;
            
            // Simple case-insensitive replacement
            const regex = new RegExp(searchTerm.replace(/[.*+?^${}()|[\]\\]/g, '\\{{@CAPTURE_INPUT_CONTENT:repomix-output}}'), 'gi');
            return text.replace(regex, match => `<span class="highlight">${match}</span>`);
        }
    </script>
</body>
</html>''')

  return os.path.join(HTML_DIR, 'index.html')

class ChatGPTExplorerHandler(SimpleHTTPRequestHandler):
    """Custom HTTP request handler for the explorer"""
    
    def __init__(self, *args, **kwargs):
        self.directory = HTML_DIR
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        """Handle GET requests"""
        if self.path == '/':
            self.path = '/index.html'
            return super().do_GET()
        
        elif self.path.startswith('/search'):
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            # Parse query parameter
            query = ''
            if '?' in self.path:
                query_params = self.path.split('?', 1)[1]
                for param in query_params.split('&'):
                    if '=' in param:
                        name, value = param.split('=', 1)
                        if name == 'q':
                            import urllib.parse
                            query = urllib.parse.unquote_plus(value)
            
            results = search_conversations(query)
            response = json.dumps({'results': results})
            self.wfile.write(response.encode())
            return
        
        elif self.path.startswith('/conversation'):
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            # Parse query parameters
            source = ''
            id = ''
            if '?' in self.path:
                query_params = self.path.split('?', 1)[1]
                for param in query_params.split('&'):
                    if '=' in param:
                        name, value = param.split('=', 1)
                        if name == 'source':
                            import urllib.parse
                            source = urllib.parse.unquote_plus(value)
                        elif name == 'id':
                            id = value
            
            conversation = get_conversation(source, id)
            if conversation:
                response = json.dumps({
                    'title': conversation['title'],
                    'content': conversation['content']
                })
            else:
                response = json.dumps({
                    'title': 'Not Found',
                    'content': 'Conversation not found'
                })
            
            self.wfile.write(response.encode())
            return
        
        else:
            return super().do_GET()

def interactive_mode():
    """Run the explorer in interactive terminal mode"""
    print("\nChatGPT Database Explorer")
    print("=" * 40)
    
    total_conversations = count_conversations()
    print(f"Total conversations found: {total_conversations}")
    
    while True:
        print("\nOptions:")
        print("1. Search conversations")
        print("2. View conversation by ID")
        print("3. Exit")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == '1':
            query = input("\nEnter search term: ").strip()
            results = search_conversations(query)
            
            if not results:
                print("No results found.")
                continue
            
            print(f"\nFound {len(results)} results:")
            for i, result in enumerate(results):
                print(f"{i+1}. [{result['source']}] {result['title']}")
            
            view_choice = input("\nEnter number to view (or 0 to return to menu): ").strip()
            try:
                choice_num = int(view_choice)
                if 1 <= choice_num <= len(results):
                    result = results[choice_num-1]
                    conversation = get_conversation(result['source'], result['id'])
                    
                    if conversation:
                        print("\n" + "="*40)
                        print(f"Title: {conversation['title']}")
                        print("="*40)
                        print(conversation['content'])
                    else:
                        print("Conversation not found.")
            except ValueError:
                print("Invalid choice.")
        
        elif choice == '2':
            source = input("\nEnter source (files/dialogue): ").strip().lower()
            if source not in ['files', 'dialogue']:
                print("Invalid source. Must be 'files' or 'dialogue'.")
                continue
            
            id_str = input("Enter ID: ").strip()
            try:
                id_num = int(id_str)
                conversation = get_conversation(source, id_num)
                
                if conversation:
                    print("\n" + "="*40)
                    print(f"Title: {conversation['title']}")
                    print("="*40)
                    print(conversation['content'])
                else:
                    print("Conversation not found.")
            except ValueError:
                print("Invalid ID. Must be a number.")
        
        elif choice == '3':
            print("\nExiting ChatGPT Database Explorer. Goodbye!")
            break
        
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")

def web_mode():
    """Run the explorer in web browser mode"""
    index_path = create_index_html()
    
    # Start the server in a separate thread
    server_address = ('', PORT)
    httpd = HTTPServer(server_address, ChatGPTExplorerHandler)
    
    server_thread = threading.Thread(target=httpd.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    print(f"\nServer started at http://localhost:{PORT}")
    print("Open this URL in your browser to use the ChatGPT Database Explorer")
    print("Press Ctrl+C to stop the server")
    
    # Open the browser
    webbrowser.open(f'http://localhost:{PORT}')
    
    try:
        # Keep the main thread alive until Ctrl+C
        while True:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down server...")
        httpd.shutdown()
        print("Server stopped. Goodbye!")

def main():
    parser = argparse.ArgumentParser(description='Simple ChatGPT Database Explorer')
    parser.add_argument('--serve', action='store_true', help='Start web server interface')
    args = parser.parse_args()
    
    if args.serve:
        web_mode()
    else:
        interactive_mode()

if __name__ == "__main__":
    main()



================================================================
End of Codebase
================================================================
```
---

## Claude
I've just received your repository contents, which includes a comprehensive codebase for processing, analyzing, and exploring ChatGPT conversation data. This appears to be a project with special focus on helping neurodivergent users analyze their conversation patterns and extract insights.

Let me break down what I see in this codebase:

Core Components
---------------

1.  **Database Infrastructure**: The code uses SQLite databases to store conversation data with specialized schema for tracking patterns relevant to neurodivergent users.
2.  **Processing Tools**:
    *   `chatgpt_processor.py`: Processes ChatGPT conversation exports
    *   `json_parser.py`: Parses ChatGPT's JSON structure
    *   `metadata_extractor.py`: Extracts conversation metadata
    *   `nlp_pipeline.py`: Provides NLP capabilities for analyzing conversations
3.  **Search and Exploration**:
    *   `simple_chatgpt_explorer.py`: A lightweight search interface
    *   `chatgpt_full_text_indexer.py`: Full-text search capabilities
    *   `chatgpt_dashboard.py`: A web dashboard for data visualization
4.  **Analysis Tools**:
    *   `chatgpt_data_analyzer.py`: Analyzes conversation patterns
    *   `chatgpt_summarizer.py`: Generates summaries of conversations

Specialized Features
--------------------

The codebase includes several neurodivergent-focused features:

*   Special interest tracking
*   Cognitive pattern detection
*   Emotional pattern analysis
*   Executive function metrics
*   Hyperfocus detection

What would you like to know or do with this codebase? I can:
------------------------------------------------------------

1.  Explain how specific components work
2.  Help you understand the database schema
3.  Suggest improvements to certain features
4.  Help you implement new features
5.  Analyze specific aspects of the code
6.  Create a development plan if you're looking to extend the project

Let me know what aspect of this codebase interests you the most!

## User
Improvements

## Claude
Recommended Improvements for the ChatGPT Data Processor Project
===============================================================

Based on my review of the codebase, here are key improvements that could enhance the functionality, performance, and user experience of your project:

1\. Database Infrastructure
---------------------------

*   **Implement database migrations**: Add a proper migration system rather than manual schema upgrades in `database_schema.py` to safely evolve the schema over time.
*   **Add connection pooling**: Implement connection pooling to reduce overhead when making frequent database connections.
*   **Implement data validation**: Add input validation before storing data to prevent corruption.
*   **Add database backup functionality**: Implement automated backups to prevent data loss.

2\. Error Handling & Logging
----------------------------

*   **Standardize error handling**: Many components have inconsistent error handling approaches that could lead to silent failures.
*   **Implement centralized logging**: Replace individual logger instances with a centralized logging configuration.
*   **Add user-friendly error messages**: Enhance error reporting with neurodivergent-friendly explanations.

3\. Performance Optimizations
-----------------------------

*   **Batch processing**: The `chatgpt_processor.py` processes each conversation sequentially, which is inefficient for large datasets.
*   **Optimize large file handling**: Current implementation loads entire files into memory, which could cause issues with very large conversations.
*   **Implement caching**: Add caching for frequently accessed data, especially in the web interfaces.

4\. Code Structure & Architecture
---------------------------------

*   **Consolidate duplicate code**: There's significant code duplication across files (especially database connection logic).
*   **Implement a proper MVC pattern**: Separate data, logic, and presentation layers more clearly.
*   **Create a unified API layer**: Develop a consistent API to access data across different scripts.

5\. NLP Pipeline Enhancements
-----------------------------

*   **Use modern language models**: Replace basic NLP with more sophisticated models (e.g., HuggingFace transformers).
*   **Improve topic detection**: Current topic extraction is simplistic and could benefit from more advanced techniques.
*   **Add more neurodivergent-specific pattern detection**: Enhance the cognitive pattern detection with more specialized markers.

6\. User Experience
-------------------

*   **Modernize web interfaces**: The web interfaces use basic styling that could be enhanced with modern frameworks.
*   **Add responsive design**: Make the dashboard mobile-friendly.
*   **Implement data visualization enhancements**: Add interactive and accessible visualizations.
*   **Add user customization options**: Allow users to customize which metrics they want to track.

7\. Security Improvements
-------------------------

*   **Add input sanitization**: There are security vulnerabilities in the web interfaces where user input isn't properly sanitized.
*   **Implement authentication**: Add basic authentication for the web interfaces.
*   **Secure database access**: Add parameterization to all SQL queries to prevent injection attacks.

8\. Testing & Quality Assurance
-------------------------------

*   **Add unit tests**: There are no tests currently, which makes maintenance difficult.
*   **Implement integration tests**: Add tests for database interactions and API endpoints.
*   **Add accessibility testing**: Ensure all interfaces are accessible, especially for neurodivergent users.

9\. Documentation
-----------------

*   **Create comprehensive API documentation**: Document all functions, classes, and modules consistently.
*   **Add user documentation**: Create guides for common use cases and workflows.
*   **Create installation/setup documentation**: Simplify the setup process.

10\. Feature Enhancements
-------------------------

*   **Implement the planned multi-sensory data experience**: Develop the innovative data sonification and haptic feedback systems mentioned in the roadmap.
*   **Expand executive function tools**: Further develop the task extraction and management features.
*   **Add export functionality**: Allow exporting insights in various formats.
*   **Implement real-time analysis**: Add capabilities for processing new conversations as they occur.

Priority Improvements
---------------------

If you need to prioritize, I recommend focusing on:

1.  Error handling and logging standardization
2.  Security improvements (especially input sanitization)
3.  Performance optimizations for large datasets
4.  Consolidating duplicate code
5.  Adding basic unit tests

These changes would provide the most immediate benefits in terms of stability, security, and maintainability.

## User
Awesome, can you do this for me please

## Claude
I'd be happy to implement improvements to this codebase. To make the changes most effective, I'll need to approach this systematically. Let me start with one critical improvement area at a time, focusing on high-impact changes that will strengthen the foundation of the project.

Let's begin with consolidating duplicate code and improving error handling, which will provide immediate benefits.

---
**Artifact:**
```python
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
```
---

Next, let's create a standardized logging utility that will provide consistent logging across all components:

---
**Artifact:**
```python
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
```
---

Now, let's improve the security of the web interfaces by implementing input sanitization and validation:

---
**Artifact:**
```python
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
    Check if a URL is safe to redirect to (prevents open redirect
```
---

## User
Continue

## Claude
I'll continue implementing the improvements to the codebase. Let's finish the security utilities module first, then move on to improving the web interface and implementing better pattern detection.

---
**Artifact:**
```python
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
```
---

Now, let's create a configuration utility to centralize configuration management across the application:

---
**Artifact:**
```python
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
```
---

Now, let's enhance the NLP pipeline to include better pattern detection for neurodivergent-focused analysis:

---
**Artifact:**
```python
#!/usr/bin/env python3
"""
Enhanced Pattern Detector for ChatGPT Data Processor

This module provides specialized pattern detection for neurodivergent-focused analysis,
including hyperfocus detection, cognitive state tracking, and executive function markers.
"""

import re
import logging
from typing import Dict, List, Any, Optional, Tuple, Set
from datetime import datetime
import json

# Import utility modules if available
try:
    from logging_utils import get_logger
    logger = get_logger("pattern_detector")
except ImportError:
    # Fallback to standard logging
    logger = logging.getLogger("pattern_detector")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)

class PatternDetector:
    """
    Enhanced pattern detector for neurodivergent-focused conversation analysis.
    """
    
    def __init__(self):
        """Initialize the pattern detector."""
        # Load pattern dictionaries and markers
        self._load_pattern_dictionaries()
    
    def _load_pattern_dictionaries(self):
        """Load pattern dictionaries for different detectors."""
        # Hyperfocus markers
        self.hyperfocus_markers = {
            # Detail-oriented language
            'detail_markers': [
                r'\bdetailed\b', r'\bprecisely\b', r'\bexactly\b', r'\bspecifically\b',
                r'\bthorough\b', r'\bcomprehensive\b', r'\bcomplete\b', r'\bexhaustive\b',
                r'\bin-depth\b', r'\bmeticulous\b', r'\bcareful\b', r'\bdetail\b',
                r'\bparticular\b', r'\bexplicit\b', r'\bprecise\b', r'\bstep[- ]by[- ]step\b'
            ],
            # Hyperfixation indicators
            'fixation_markers': [
                r'\bobsessed\b', r'\bfixated\b', r'\bhyper[-]?focus\b', r'\bfascinated\b',
                r'\breally into\b', r'\bdeep dive\b', r'\bdown the rabbit hole\b',
                r'\bdeep interest\b', r'\bspecial interest\b', r'\bhyper[-]?fixation\b'
            ],
            # Extended elaboration indicators
            'elaboration_markers': [
                r'\bfurthermore\b', r'\badditionally\b', r'\bmoreover\b', r'\balso\b',
                r'\bbesides\b', r'\bin addition\b', r'\bfurther\b', r'\bbeyond that\b'
            ]
        }
        
        # Executive function markers
        self.executive_function_markers = {
            # Task management
            'task_markers': [
                r'\btask\b', r'\bto-do\b', r'\bto do\b', r'\bremind me\b', r'\bremember to\b',
                r'\bneed to\b.*?\b(do|complete|finish|start|begin)\b',
                r'\bshould\b.*?\b(do|complete|finish|start|begin)\b',
                r'\bhave to\b.*?\b(do|complete|finish|start|begin)\b'
            ],
            # Planning language
            'planning_markers': [
                r'\bplan\b', r'\bschedule\b', r'\bstrategy\b', r'\bapproach\b', r'\bmethod\b',
                r'\bsystem\b', r'\bprocess\b', r'\bprocedure\b', r'\borganize\b', r'\barrange\b',
                r'\bprepare\b', r'\bset up\b', r'\boutline\b', r'\bstructure\b', r'\bframework\b'
            ],
            # Time management
            'time_markers': [
                r'\bdeadline\b', r'\bschedule\b', r'\bdue\b', r'\bin time\b', r'\bon time\b',
                r'\btimeline\b', r'\bdue date\b', r'\btime frame\b', r'\btime limit\b',
                r'\bdelayed\b', r'\blate\b', r'\bearly\b', r'\bpunctual\b', r'\bprompt\b'
            ],
            # Working memory indicators
            'memory_markers': [
                r'\bforget\b', r'\bremember\b', r'\bmemory\b', r'\brecall\b', r'\bremind\b',
                r'\bkeep in mind\b', r'\bnote that\b', r'\bdon\'t forget\b', r'\bhave trouble remembering\b',
                r'\bdifficulty remembering\b', r'\bhard to remember\b', r'\bcan\'t remember\b'
            ],
            # Organization language
            'organization_markers': [
                r'\borganize\b', r'\barrange\b', r'\bcategorize\b', r'\bsort\b', r'\bclassify\b',
                r'\bgroup\b', r'\bprioritize\b', r'\border\b', r'\bstructure\b', r'\bsystem\b'
            ]
        }
        
        # Emotional regulation markers
        self.emotional_regulation_markers = {
            # Anxiety indicators
            'anxiety_markers': [
                r'\banxious\b', r'\banxiety\b', r'\bworried\b', r'\bworry\b', r'\bnervous\b',
                r'\bstressed\b', r'\bstress\b', r'\bpanic\b', r'\boverwhelm\b', r'\bfear\b',
                r'\bscared\b', r'\buneasy\b', r'\bapprehensive\b', r'\bdistressed\b'
            ],
            # Frustration indicators
            'frustration_markers': [
                r'\bfrustrated\b', r'\bfrustration\b', r'\bannoyed\b', r'\bannoying\b',
                r'\birritated\b', r'\birritation\b', r'\bagitated\b', r'\baggravated\b',
                r'\bexasperated\b', r'\bdisappointed\b', r'\bdisappointing\b', r'\bdiscouraged\b'
            ],
            # Overwhelm indicators
            'overwhelm_markers': [
                r'\boverwhelmed\b', r'\boverwhelming\b', r'\btoo much\b', r'\bexcessive\b',
                r'\bbombarded\b', r'\binundated\b', r'\boverloaded\b', r'\boverflow\b',
                r'\bcan\'t handle\b', r'\btoo many\b', r'\bshutdown\b', r'\bmeltdown\b'
            ],
            # Uncertainty indicators
            'uncertainty_markers': [
                r'\bunsure\b', r'\buncertain\b', r'\bmaybe\b', r'\bperhaps\b', r'\bpossibly\b',
                r'\bnot sure\b', r'\bconfused\b', r'\bconfusion\b', r'\bambiguous\b',
                r'\bambiguity\b', r'\bunclear\b', r'\bnot clear\b', r'\bhesitant\b'
            ],
            # Positive emotion indicators
            'positive_emotion_markers': [
                r'\bhappy\b', r'\bjoy\b', r'\bexcited\b', r'\bexcitement\b', r'\bthrilled\b',
                r'\bpleased\b', r'\bglad\b', r'\bdelight\b', r'\bdelighted\b', r'\bsatisfied\b',
                r'\bcontent\b', r'\bgrateful\b', r'\bappreciate\b', r'\benjoy\b', r'\benjoyed\b'
            ]
        }
        
        # Social interaction markers
        self.social_interaction_markers = {
            # Social anxiety indicators
            'social_anxiety_markers': [
                r'\bsocial anxiety\b', r'\bsocially anxious\b', r'\bsocial situation\b',
                r'\bself-conscious\b', r'\bjudged\b', r'\bawkward\b', r'\bembarrass\b',
                r'\bhard to talk\b', r'\bdifficult to talk\b', r'\bnervous around\b'
            ],
            # Communication difficulties
            'communication_markers': [
                r'\bmisunderstand\b', r'\bmisinterpreted\b', r'\bmiscommunication\b',
                r'\bunintentionally\b', r'\boffended\b', r'\btone\b', r'\bsarcasm\b',
                r'\bliteral\b', r'\bfigure of speech\b', r'\bhard to express\b',
                r'\bdifficulty expressing\b', r'\btrouble communicating\b'
            ],
            # Masking indicators
            'masking_markers': [
                r'\bmask\b', r'\bmasking\b', r'\bcamouflage\b', r'\bpretend\b', r'\bact normal\b',
                r'\bfit in\b', r'\bblend in\b', r'\bhide\b', r'\bsuppress\b', r'\bmimic\b',
                r'\bcopy\b', r'\bscript\b', r'\bprepared\b', r'\bexhausted after\b'
            ]
        }
        
        # Sensory processing markers
        self.sensory_processing_markers = {
            # Sensory sensitivity
            'sensitivity_markers': [
                r'\bsensitive to\b', r'\boverstimulated\b', r'\boverstimulation\b',
                r'\boverwhelming\b', r'\btoo (loud|bright|strong|intense)\b',
                r'\bcan\'t stand\b', r'\birritated by\b', r'\bdistracted by\b',
                r'\bsensory\b', r'\btrigger\b', r'\boverload\b'
            ],
            # Specific sensory terms
            'sensory_term_markers': [
                r'\blight\b', r'\bsound\b', r'\bnoise\b', r'\btexture\b', r'\bsmell\b',
                r'\btaste\b', r'\btouch\b', r'\bhaptic\b', r'\btactile\b', r'\bvisual\b',
                r'\bauditory\b', r'\bolfactory\b', r'\bgustatory\b', r'\bproprioceptive\b'
            ],
            # Sensory seeking
            'sensory_seeking_markers': [
                r'\bstim\b', r'\bstimming\b', r'\bstimulatory\b', r'\bsatisfying\b',
                r'\bcalming\b', r'\bsoothing\b', r'\brepetitive\b', r'\bself-soothing\b',
                r'\bfidget\b', r'\bfidgeting\b', r'\brock\b', r'\brocking\b', r'\bflap\b'
            ]
        }
        
        # Special interest markers
        self.special_interest_markers = {
            # Interest intensity
            'interest_intensity_markers': [
                r'\bspecial interest\b', r'\bhyper[-]?fixation\b', r'\bobsessed\b',
                r'\bpassionate about\b', r'\blove\b', r'\badore\b', r'\bfascinated\b',
                r'\bintense interest\b', r'\bfavorite\b', r'\bhours\b.*?\bresearch\b',
                r'\bexpert\b', r'\bcollect\b', r'\bcollection\b'
            ],
            # Knowledge depth
            'knowledge_depth_markers': [
                r'\bextensive[ly]?\b', r'\bdeep[ly]?\b', r'\bdetailed\b', r'\bthoroughly\b',
                r'\bin-depth\b', r'\bcomprehensive[ly]?\b', r'\bresearch\b', r'\bstudy\b',
                r'\banalyzed\b', r'\bmemorized\b', r'\bknow everything\b', r'\bcatalog\b'
            ],
            # Time allocation
            'time_allocation_markers': [
                r'\bhours\b', r'\ball day\b', r'\blate into the night\b', r'\blose track of time\b',
                r'\btime flies\b', r'\bhyper[-]?focus\b', r'\bimmersed\b', r'\bengrossed\b',
                r'\bthinking about\b.*?\ball the time\b', r'\bconstantly\b'
            ]
        }
    
    def detect_patterns(self, text: str) -> Dict[str, Any]:
        """
        Detect neurodivergent-specific patterns in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of detected patterns
        """
        if not text:
            return {}
        
        results = {
            'hyperfocus': self.detect_hyperfocus(text),
            'executive_function': self.detect_executive_function(text),
            'emotional_regulation': self.detect_emotional_regulation(text),
            'social_interaction': self.detect_social_interaction(text),
            'sensory_processing': self.detect_sensory_processing(text),
            'special_interests': self.detect_special_interests(text),
            'cognitive_load': self.estimate_cognitive_load(text),
            'communication_style': self.analyze_communication_style(text)
        }
        
        # Add overall pattern summary
        results['summary'] = self._create_pattern_summary(results)
        
        return results
    
    def detect_hyperfocus(self, text: str) -> Dict[str, Any]:
        """
        Detect indicators of hyperfocus in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of hyperfocus indicators
        """
        results = {
            'detail_oriented': 0,
            'fixation_indicators': 0,
            'elaboration_patterns': 0,
            'long_messages': 0,
            'detected_markers': []
        }
        
        # Check detail-oriented language
        for pattern in self.hyperfocus_markers['detail_markers']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                results['detail_oriented'] += len(matches)
                results['detected_markers'].extend(matches)
        
        # Check fixation indicators
        for pattern in self.hyperfocus_markers['fixation_markers']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                results['fixation_indicators'] += len(matches)
                results['detected_markers'].extend(matches)
        
        # Check elaboration patterns
        for pattern in self.hyperfocus_markers['elaboration_markers']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                results['elaboration_patterns'] += len(matches)
                results['detected_markers'].extend(matches)
        
        # Check for long messages
        paragraphs = text.split('\n\n')
        for paragraph in paragraphs:
            if len(paragraph.split()) > 100:  # More than 100 words in a single paragraph
                results['long_messages'] += 1
        
        # Calculate hyperfocus score (0-100)
        detail_score = min(results['detail_oriented'] * 5, 30)
        fixation_score = min(results['fixation_indicators'] * 10, 30)
        elaboration_score = min(results['elaboration_patterns'] * 5, 20)
        length_score = min(results['long_messages'] * 5, 20)
        
        total_score = detail_score + fixation_score + elaboration_score + length_score
        results['hyperfocus_score'] = min(total_score, 100)
        
        # Determine confidence level
        if results['hyperfocus_score'] >= 70:
            results['confidence'] = 'high'
        elif results['hyperfocus_score'] >= 40:
            results['confidence'] = 'medium'
        else:
            results['confidence'] = 'low'
        
        return results
    
    def detect_executive_function(self, text: str) -> Dict[str, Any]:
        """
        Detect executive function markers in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of executive function indicators
        """
        results = {
            'task_management': 0,
            'planning': 0,
            'time_management': 0,
            'working_memory': 0,
            'organization': 0,
            'detected_markers': {},
            'potential_tasks': []
        }
        
        # Check each marker category
        for category, patterns in self.executive_function_markers.items():
            results['detected_markers'][category] = []
            
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                if matches:
                    key = category.replace('_markers', '')
                    results[key] += len(matches)
                    results['detected_markers'][category].extend(matches)
        
        # Extract potential tasks
        task_sentences = []
        sentences = re.split(r'[.!?]+', text)
        
        for sentence in sentences:
            for pattern in self.executive_function_markers['task_markers']:
                if re.search(pattern, sentence, re.IGNORECASE):
                    clean_sentence = sentence.strip()
                    if clean_sentence and clean_sentence not in task_sentences:
                        task_sentences.append(clean_sentence)
        
        results['potential_tasks'] = task_sentences[:5]  # Limit to top 5 tasks
        
        # Calculate executive function scores
        results['planning_score'] = min(results['planning'] * 5, 100)
        results['organization_score'] = min(results['organization'] * 5, 100)
        results['memory_challenges'] = min(results['working_memory'] * 5, 100)
        results['task_tracking_score'] = min(results['task_management'] * 5, 100)
        results['time_awareness_score'] = min(results['time_management'] * 5, 100)
        
        # Calculate overall executive function score
        results['executive_function_score'] = (
            results['planning_score'] + 
            results['organization_score'] + 
            results['memory_challenges'] + 
            results['task_tracking_score'] + 
            results['time_awareness_score']
        ) / 5
        
        return results
    
    def detect_emotional_regulation(self, text: str) -> Dict[str, Any]:
        """
        Detect emotional regulation patterns in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of emotional regulation indicators
        """
        results = {
            'anxiety': 0,
            'frustration': 0,
            'overwhelm': 0,
            'uncertainty': 0,
            'positive_emotion': 0,
            'detected_markers': {},
            'emotional_volatility': 0
        }
        
        # Check each emotion category
        for category, patterns in self.emotional_regulation_markers.items():
            results['detected_markers'][category] = []
            
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                if matches:
                    key = category.replace('_markers', '')
                    results[key] += len(matches)
                    results['detected_markers'][category].extend(matches)
        
        # Calculate emotional indices
        negative_emotions = results['anxiety'] + results['frustration'] + results['overwhelm']
        positive_emotions = results['positive_emotion']
        
        # Calculate emotional volatility (changes between positive and negative)
        # Higher score means more emotional volatility
        results['emotional_balance'] = positive_emotions - negative_emotions
        
        # Split text into segments and check for emotional shifts
        paragraphs = text.split('\n\n')
        prev_emotion = None
        shifts = 0
        
        for paragraph in paragraphs:
            current_emotion = self._get_dominant_emotion(paragraph)
            
            if prev_emotion is not None and current_emotion != prev_emotion:
                shifts += 1
            
            prev_emotion = current_emotion
        
        results['emotional_shifts'] = shifts
        results['emotional_volatility'] = min(shifts * 10, 100)
        
        # Overall emotional regulation score (lower means more challenges)
        regulation_score = 100 - (
            (results['anxiety'] * 5) + 
            (results['frustration'] * 5) + 
            (results['overwhelm'] * 10) + 
            (results['emotional_volatility'] / 2)
        )
        
        results['emotional_regulation_score'] = max(0, min(100, regulation_score))
        
        return results
    
    def _get_dominant_emotion(self, text: str) -> Optional[str]:
        """
        Get the dominant emotion in a text segment.
        
        Args:
            text: Text segment to analyze
            
        Returns:
            Dominant emotion or None
        """
        emotion_counts = {
            'anxiety': 0,
            'frustration': 0,
            'overwhelm': 0,
            'positive_emotion': 0
        }
        
        # Count emotion markers
        for emotion, patterns in {
            'anxiety': self.emotional_regulation_markers['anxiety_markers'],
            'frustration': self.emotional_regulation_markers['frustration_markers'],
            'overwhelm': self.emotional_regulation_markers['overwhelm_markers'],
            'positive_emotion': self.emotional_regulation_markers['positive_emotion_markers']
        }.items():
            for pattern in patterns:
                emotion_counts[emotion] += len(re.findall(pattern, text, re.IGNORECASE))
        
        # Find the dominant emotion
        max_count = 0
        dominant_emotion = None
        
        for emotion, count in emotion_counts.items():
            if count > max_count:
                max_count = count
                dominant_emotion = emotion
        
        return dominant_emotion
    
    def detect_social_interaction(self, text: str) -> Dict[str, Any]:
```
---

## User
contin

## Claude
Let me continue working on the improved pattern detector module, adding the remaining methods and finishing the implementation.

---
**Artifact:**
```python
#!/usr/bin/env python3
"""
Enhanced Pattern Detector for ChatGPT Data Processor

This module provides specialized pattern detection for neurodivergent-focused analysis,
including hyperfocus detection, cognitive state tracking, and executive function markers.
"""

import re
import logging
from typing import Dict, List, Any, Optional, Tuple, Set
from datetime import datetime
import json

# Import utility modules if available
try:
    from logging_utils import get_logger
    logger = get_logger("pattern_detector")
except ImportError:
    # Fallback to standard logging
    logger = logging.getLogger("pattern_detector")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)

class PatternDetector:
    """
    Enhanced pattern detector for neurodivergent-focused conversation analysis.
    """
    
    def __init__(self):
        """Initialize the pattern detector."""
        # Load pattern dictionaries and markers
        self._load_pattern_dictionaries()
    
    def _load_pattern_dictionaries(self):
        """Load pattern dictionaries for different detectors."""
        # Hyperfocus markers
        self.hyperfocus_markers = {
            # Detail-oriented language
            'detail_markers': [
                r'\bdetailed\b', r'\bprecisely\b', r'\bexactly\b', r'\bspecifically\b',
                r'\bthorough\b', r'\bcomprehensive\b', r'\bcomplete\b', r'\bexhaustive\b',
                r'\bin-depth\b', r'\bmeticulous\b', r'\bcareful\b', r'\bdetail\b',
                r'\bparticular\b', r'\bexplicit\b', r'\bprecise\b', r'\bstep[- ]by[- ]step\b'
            ],
            # Hyperfixation indicators
            'fixation_markers': [
                r'\bobsessed\b', r'\bfixated\b', r'\bhyper[-]?focus\b', r'\bfascinated\b',
                r'\breally into\b', r'\bdeep dive\b', r'\bdown the rabbit hole\b',
                r'\bdeep interest\b', r'\bspecial interest\b', r'\bhyper[-]?fixation\b'
            ],
            # Extended elaboration indicators
            'elaboration_markers': [
                r'\bfurthermore\b', r'\badditionally\b', r'\bmoreover\b', r'\balso\b',
                r'\bbesides\b', r'\bin addition\b', r'\bfurther\b', r'\bbeyond that\b'
            ]
        }
        
        # Executive function markers
        self.executive_function_markers = {
            # Task management
            'task_markers': [
                r'\btask\b', r'\bto-do\b', r'\bto do\b', r'\bremind me\b', r'\bremember to\b',
                r'\bneed to\b.*?\b(do|complete|finish|start|begin)\b',
                r'\bshould\b.*?\b(do|complete|finish|start|begin)\b',
                r'\bhave to\b.*?\b(do|complete|finish|start|begin)\b'
            ],
            # Planning language
            'planning_markers': [
                r'\bplan\b', r'\bschedule\b', r'\bstrategy\b', r'\bapproach\b', r'\bmethod\b',
                r'\bsystem\b', r'\bprocess\b', r'\bprocedure\b', r'\borganize\b', r'\barrange\b',
                r'\bprepare\b', r'\bset up\b', r'\boutline\b', r'\bstructure\b', r'\bframework\b'
            ],
            # Time management
            'time_markers': [
                r'\bdeadline\b', r'\bschedule\b', r'\bdue\b', r'\bin time\b', r'\bon time\b',
                r'\btimeline\b', r'\bdue date\b', r'\btime frame\b', r'\btime limit\b',
                r'\bdelayed\b', r'\blate\b', r'\bearly\b', r'\bpunctual\b', r'\bprompt\b'
            ],
            # Working memory indicators
            'memory_markers': [
                r'\bforget\b', r'\bremember\b', r'\bmemory\b', r'\brecall\b', r'\bremind\b',
                r'\bkeep in mind\b', r'\bnote that\b', r'\bdon\'t forget\b', r'\bhave trouble remembering\b',
                r'\bdifficulty remembering\b', r'\bhard to remember\b', r'\bcan\'t remember\b'
            ],
            # Organization language
            'organization_markers': [
                r'\borganize\b', r'\barrange\b', r'\bcategorize\b', r'\bsort\b', r'\bclassify\b',
                r'\bgroup\b', r'\bprioritize\b', r'\border\b', r'\bstructure\b', r'\bsystem\b'
            ]
        }
        
        # Emotional regulation markers
        self.emotional_regulation_markers = {
            # Anxiety indicators
            'anxiety_markers': [
                r'\banxious\b', r'\banxiety\b', r'\bworried\b', r'\bworry\b', r'\bnervous\b',
                r'\bstressed\b', r'\bstress\b', r'\bpanic\b', r'\boverwhelm\b', r'\bfear\b',
                r'\bscared\b', r'\buneasy\b', r'\bapprehensive\b', r'\bdistressed\b'
            ],
            # Frustration indicators
            'frustration_markers': [
                r'\bfrustrated\b', r'\bfrustration\b', r'\bannoyed\b', r'\bannoying\b',
                r'\birritated\b', r'\birritation\b', r'\bagitated\b', r'\baggravated\b',
                r'\bexasperated\b', r'\bdisappointed\b', r'\bdisappointing\b', r'\bdiscouraged\b'
            ],
            # Overwhelm indicators
            'overwhelm_markers': [
                r'\boverwhelmed\b', r'\boverwhelming\b', r'\btoo much\b', r'\bexcessive\b',
                r'\bbombarded\b', r'\binundated\b', r'\boverloaded\b', r'\boverflow\b',
                r'\bcan\'t handle\b', r'\btoo many\b', r'\bshutdown\b', r'\bmeltdown\b'
            ],
            # Uncertainty indicators
            'uncertainty_markers': [
                r'\bunsure\b', r'\buncertain\b', r'\bmaybe\b', r'\bperhaps\b', r'\bpossibly\b',
                r'\bnot sure\b', r'\bconfused\b', r'\bconfusion\b', r'\bambiguous\b',
                r'\bambiguity\b', r'\bunclear\b', r'\bnot clear\b', r'\bhesitant\b'
            ],
            # Positive emotion indicators
            'positive_emotion_markers': [
                r'\bhappy\b', r'\bjoy\b', r'\bexcited\b', r'\bexcitement\b', r'\bthrilled\b',
                r'\bpleased\b', r'\bglad\b', r'\bdelight\b', r'\bdelighted\b', r'\bsatisfied\b',
                r'\bcontent\b', r'\bgrateful\b', r'\bappreciate\b', r'\benjoy\b', r'\benjoyed\b'
            ]
        }
        
        # Social interaction markers
        self.social_interaction_markers = {
            # Social anxiety indicators
            'social_anxiety_markers': [
                r'\bsocial anxiety\b', r'\bsocially anxious\b', r'\bsocial situation\b',
                r'\bself-conscious\b', r'\bjudged\b', r'\bawkward\b', r'\bembarrass\b',
                r'\bhard to talk\b', r'\bdifficult to talk\b', r'\bnervous around\b'
            ],
            # Communication difficulties
            'communication_markers': [
                r'\bmisunderstand\b', r'\bmisinterpreted\b', r'\bmiscommunication\b',
                r'\bunintentionally\b', r'\boffended\b', r'\btone\b', r'\bsarcasm\b',
                r'\bliteral\b', r'\bfigure of speech\b', r'\bhard to express\b',
                r'\bdifficulty expressing\b', r'\btrouble communicating\b'
            ],
            # Masking indicators
            'masking_markers': [
                r'\bmask\b', r'\bmasking\b', r'\bcamouflage\b', r'\bpretend\b', r'\bact normal\b',
                r'\bfit in\b', r'\bblend in\b', r'\bhide\b', r'\bsuppress\b', r'\bmimic\b',
                r'\bcopy\b', r'\bscript\b', r'\bprepared\b', r'\bexhausted after\b'
            ]
        }
        
        # Sensory processing markers
        self.sensory_processing_markers = {
            # Sensory sensitivity
            'sensitivity_markers': [
                r'\bsensitive to\b', r'\boverstimulated\b', r'\boverstimulation\b',
                r'\boverwhelming\b', r'\btoo (loud|bright|strong|intense)\b',
                r'\bcan\'t stand\b', r'\birritated by\b', r'\bdistracted by\b',
                r'\bsensory\b', r'\btrigger\b', r'\boverload\b'
            ],
            # Specific sensory terms
            'sensory_term_markers': [
                r'\blight\b', r'\bsound\b', r'\bnoise\b', r'\btexture\b', r'\bsmell\b',
                r'\btaste\b', r'\btouch\b', r'\bhaptic\b', r'\btactile\b', r'\bvisual\b',
                r'\bauditory\b', r'\bolfactory\b', r'\bgustatory\b', r'\bproprioceptive\b'
            ],
            # Sensory seeking
            'sensory_seeking_markers': [
                r'\bstim\b', r'\bstimming\b', r'\bstimulatory\b', r'\bsatisfying\b',
                r'\bcalming\b', r'\bsoothing\b', r'\brepetitive\b', r'\bself-soothing\b',
                r'\bfidget\b', r'\bfidgeting\b', r'\brock\b', r'\brocking\b', r'\bflap\b'
            ]
        }
        
        # Special interest markers
        self.special_interest_markers = {
            # Interest intensity
            'interest_intensity_markers': [
                r'\bspecial interest\b', r'\bhyper[-]?fixation\b', r'\bobsessed\b',
                r'\bpassionate about\b', r'\blove\b', r'\badore\b', r'\bfascinated\b',
                r'\bintense interest\b', r'\bfavorite\b', r'\bhours\b.*?\bresearch\b',
                r'\bexpert\b', r'\bcollect\b', r'\bcollection\b'
            ],
            # Knowledge depth
            'knowledge_depth_markers': [
                r'\bextensive[ly]?\b', r'\bdeep[ly]?\b', r'\bdetailed\b', r'\bthoroughly\b',
                r'\bin-depth\b', r'\bcomprehensive[ly]?\b', r'\bresearch\b', r'\bstudy\b',
                r'\banalyzed\b', r'\bmemorized\b', r'\bknow everything\b', r'\bcatalog\b'
            ],
            # Time allocation
            'time_allocation_markers': [
                r'\bhours\b', r'\ball day\b', r'\blate into the night\b', r'\blose track of time\b',
                r'\btime flies\b', r'\bhyper[-]?focus\b', r'\bimmersed\b', r'\bengrossed\b',
                r'\bthinking about\b.*?\ball the time\b', r'\bconstantly\b'
            ]
        }
    
    def detect_patterns(self, text: str) -> Dict[str, Any]:
        """
        Detect neurodivergent-specific patterns in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of detected patterns
        """
        if not text:
            return {}
        
        results = {
            'hyperfocus': self.detect_hyperfocus(text),
            'executive_function': self.detect_executive_function(text),
            'emotional_regulation': self.detect_emotional_regulation(text),
            'social_interaction': self.detect_social_interaction(text),
            'sensory_processing': self.detect_sensory_processing(text),
            'special_interests': self.detect_special_interests(text),
            'cognitive_load': self.estimate_cognitive_load(text),
            'communication_style': self.analyze_communication_style(text)
        }
        
        # Add overall pattern summary
        results['summary'] = self._create_pattern_summary(results)
        
        return results
    
    def detect_hyperfocus(self, text: str) -> Dict[str, Any]:
        """
        Detect indicators of hyperfocus in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of hyperfocus indicators
        """
        results = {
            'detail_oriented': 0,
            'fixation_indicators': 0,
            'elaboration_patterns': 0,
            'long_messages': 0,
            'detected_markers': []
        }
        
        # Check detail-oriented language
        for pattern in self.hyperfocus_markers['detail_markers']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                results['detail_oriented'] += len(matches)
                results['detected_markers'].extend(matches)
        
        # Check fixation indicators
        for pattern in self.hyperfocus_markers['fixation_markers']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                results['fixation_indicators'] += len(matches)
                results['detected_markers'].extend(matches)
        
        # Check elaboration patterns
        for pattern in self.hyperfocus_markers['elaboration_markers']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                results['elaboration_patterns'] += len(matches)
                results['detected_markers'].extend(matches)
        
        # Check for long messages
        paragraphs = text.split('\n\n')
        for paragraph in paragraphs:
            if len(paragraph.split()) > 100:  # More than 100 words in a single paragraph
                results['long_messages'] += 1
        
        # Calculate hyperfocus score (0-100)
        detail_score = min(results['detail_oriented'] * 5, 30)
        fixation_score = min(results['fixation_indicators'] * 10, 30)
        elaboration_score = min(results['elaboration_patterns'] * 5, 20)
        length_score = min(results['long_messages'] * 5, 20)
        
        total_score = detail_score + fixation_score + elaboration_score + length_score
        results['hyperfocus_score'] = min(total_score, 100)
        
        # Determine confidence level
        if results['hyperfocus_score'] >= 70:
            results['confidence'] = 'high'
        elif results['hyperfocus_score'] >= 40:
            results['confidence'] = 'medium'
        else:
            results['confidence'] = 'low'
        
        return results
    
    def detect_executive_function(self, text: str) -> Dict[str, Any]:
        """
        Detect executive function markers in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of executive function indicators
        """
        results = {
            'task_management': 0,
            'planning': 0,
            'time_management': 0,
            'working_memory': 0,
            'organization': 0,
            'detected_markers': {},
            'potential_tasks': []
        }
        
        # Check each marker category
        for category, patterns in self.executive_function_markers.items():
            results['detected_markers'][category] = []
            
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                if matches:
                    key = category.replace('_markers', '')
                    results[key] += len(matches)
                    results['detected_markers'][category].extend(matches)
        
        # Extract potential tasks
        task_sentences = []
        sentences = re.split(r'[.!?]+', text)
        
        for sentence in sentences:
            for pattern in self.executive_function_markers['task_markers']:
                if re.search(pattern, sentence, re.IGNORECASE):
                    clean_sentence = sentence.strip()
                    if clean_sentence and clean_sentence not in task_sentences:
                        task_sentences.append(clean_sentence)
        
        results['potential_tasks'] = task_sentences[:5]  # Limit to top 5 tasks
        
        # Calculate executive function scores
        results['planning_score'] = min(results['planning'] * 5, 100)
        results['organization_score'] = min(results['organization'] * 5, 100)
        results['memory_challenges'] = min(results['working_memory'] * 5, 100)
        results['task_tracking_score'] = min(results['task_management'] * 5, 100)
        results['time_awareness_score'] = min(results['time_management'] * 5, 100)
        
        # Calculate overall executive function score
        results['executive_function_score'] = (
            results['planning_score'] + 
            results['organization_score'] + 
            results['memory_challenges'] + 
            results['task_tracking_score'] + 
            results['time_awareness_score']
        ) / 5
        
        return results
    
    def detect_emotional_regulation(self, text: str) -> Dict[str, Any]:
        """
        Detect emotional regulation patterns in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of emotional regulation indicators
        """
        results = {
            'anxiety': 0,
            'frustration': 0,
            'overwhelm': 0,
            'uncertainty': 0,
            'positive_emotion': 0,
            'detected_markers': {},
            'emotional_volatility': 0
        }
        
        # Check each emotion category
        for category, patterns in self.emotional_regulation_markers.items():
            results['detected_markers'][category] = []
            
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                if matches:
                    key = category.replace('_markers', '')
                    results[key] += len(matches)
                    results['detected_markers'][category].extend(matches)
        
        # Calculate emotional indices
        negative_emotions = results['anxiety'] + results['frustration'] + results['overwhelm']
        positive_emotions = results['positive_emotion']
        
        # Calculate emotional volatility (changes between positive and negative)
        # Higher score means more emotional volatility
        results['emotional_balance'] = positive_emotions - negative_emotions
        
        # Split text into segments and check for emotional shifts
        paragraphs = text.split('\n\n')
        prev_emotion = None
        shifts = 0
        
        for paragraph in paragraphs:
            current_emotion = self._get_dominant_emotion(paragraph)
            
            if prev_emotion is not None and current_emotion != prev_emotion:
                shifts += 1
            
            prev_emotion = current_emotion
        
        results['emotional_shifts'] = shifts
        results['emotional_volatility'] = min(shifts * 10, 100)
        
        # Overall emotional regulation score (lower means more challenges)
        regulation_score = 100 - (
            (results['anxiety'] * 5) + 
            (results['frustration'] * 5) + 
            (results['overwhelm'] * 10) + 
            (results['emotional_volatility'] / 2)
        )
        
        results['emotional_regulation_score'] = max(0, min(100, regulation_score))
        
        return results
    
    def _get_dominant_emotion(self, text: str) -> Optional[str]:
        """
        Get the dominant emotion in a text segment.
        
        Args:
            text: Text segment to analyze
            
        Returns:
            Dominant emotion or None
        """
        emotion_counts = {
            'anxiety': 0,
            'frustration': 0,
            'overwhelm': 0,
            'positive_emotion': 0
        }
        
        # Count emotion markers
        for emotion, patterns in {
            'anxiety': self.emotional_regulation_markers['anxiety_markers'],
            'frustration': self.emotional_regulation_markers['frustration_markers'],
            'overwhelm': self.emotional_regulation_markers['overwhelm_markers'],
            'positive_emotion': self.emotional_regulation_markers['positive_emotion_markers']
        }.items():
            for pattern in patterns:
                emotion_counts[emotion] += len(re.findall(pattern, text, re.IGNORECASE))
        
        # Find the dominant emotion
        max_count = 0
        dominant_emotion = None
        
        for emotion, count in emotion_counts.items():
            if count > max_count:
                max_count = count
                dominant_emotion = emotion
        
        return dominant_emotion
    
    def detect_social_interaction(self, text: str) -> Dict[str, Any]:
        """
        Detect social interaction patterns in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of social interaction indicators
        """
        results = {
            'social_anxiety': 0,
            'communication_challenges': 0,
            'masking': 0,
            'detected_markers': {},
            'challenging_scenarios': []
        }
        
        # Check each social category
        for category, patterns in self.social_interaction_markers.items():
            results['detected_markers'][category] = []
            
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                if matches:
                    key = category.replace('_markers', '')
                    results[key] += len(matches)
                    results['detected_markers'][category].extend(matches)
        
        # Identify potentially challenging social scenarios
        social_scenario_markers = [
            r'\b(social|group|party|meeting|interview|conversation)\b.*?\b(difficult|challenging|hard|struggle|anxiety|anxious|nervous|uncomfortable)\b',
            r'\b(misunderstood|misinterpreted|miscommunication)\b',
            r'\b(trouble|difficult|hard)\b.*?\b(express|communicate|explain)\b',
            r'\b(avoid|evade|escape)\b.*?\b(social|group|party|meeting|gathering)\b'
        ]
        
        for pattern in social_scenario_markers:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                # Get the sentence containing the match
                start = max(0, text.rfind('.', 0, match.start()) + 1)
                end = text.find('.', match.end())
                if end == -1:
                    end = len(text)
                
                sentence = text[start:end].strip()
                if sentence and sentence not in results['challenging_scenarios']:
                    results['challenging_scenarios'].append(sentence)
        
        # Calculate social interaction scores
        results['social_anxiety_score'] = min(results['social_anxiety'] * 10, 100)
        results['communication_challenge_score'] = min(results['communication_challenges'] * 10, 100)
        results['masking_score'] = min(results['masking'] * 10, 100)
        
        # Overall social interaction score (lower means more challenges)
        social_score = 100 - (
            (results['social_anxiety_score'] * 0.4) + 
            (results['communication_challenge_score'] * 0.4) + 
            (results['masking_score'] * 0.2)
        )
        
        results['social_interaction_score'] = max(0, min(100, social_score))
        
        return results
    
    def detect_sensory_processing(self, text: str) -> Dict[str, Any]:
        """
        Detect sensory processing patterns in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of sensory processing indicators
        """
        results = {
            'sensitivity': 0,
            'sensory_term': 0,
            'sensory_seeking': 0,
            'detected_markers': {},
            'sensory_mentions': []
        }
        
        # Check each sensory category
        for category, patterns in self.sensory_processing_markers.items():
            results['detected_markers'][category] = []
            
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                if matches:
                    key = category.replace('_markers', '')
                    results[key] += len(matches)
                    results['detected_markers'][category].extend(matches)
        
        # Identify specific sensory mentions
        sensory_types = {
            'visual': [r'\blight\b', r'\bbright\b', r'\bvisual\b', r'\bsee\b', r'\bseeing\b', r'\bflash\b'],
            'auditory': [r'\bsound\b', r'\bnoise\b', r'\bloud\b', r'\bauditory\b', r'\bhear\b', r'\bhearing\b'],
            'tactile': [r'\btouch\b', r'\btexture\b', r'\btactile\b', r'\bfeel\b', r'\bfeeling\b', r'\bfabric\b'],
            'olfactory': [r'\bsmell\b', r'\bodor\b', r'\bolfactory\b', r'\bscent\b', r'\baroma\b', r'\bfragrance\b'],
            'gustatory': [r'\btaste\b', r'\bflavor\b', r'\bgustatory\b', r'\bpalate\b', r'\btongue\b', r'\bmouth\b'],
            'proprioceptive': [r'\bproprioceptive\b', r'\bbalance\b', r'\bcoordination\b', r'\bspace\b', r'\bposture\b']
        }
        
        for sensory_type, patterns in sensory_types.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    results['sensory_mentions'].append(sensory_type)
                    break
        
        # Remove duplicates
        results['sensory_mentions'] = list(set(results['sensory_mentions']))
        
        # Calculate sensory processing scores
        results['sensitivity_score'] = min(results['sensitivity'] * 10, 100)
        results['sensory_seeking_score'] = min(results['sensory_seeking'] * 10, 100)
        
        # Overall sensory processing score
        # Higher score indicates more sensory processing differences
        results['sensory_processing_score'] = (
            (results['sensitivity_score'] * 0.7) + 
            (results['sensory_seeking_score'] * 0.3)
        )
        
        return results
    
    def detect_special_interests(self, text: str) -> Dict[str, Any]:
        """
        Detect special interest patterns in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of special interest indicators
        """
        results = {
            'interest_intensity': 0,
            'knowledge_depth': 0,
            'time_allocation': 0,
            'detected_markers': {},
            'potential_interests': []
        }
        
        # Check each special interest category
        for category, patterns in self.special_interest_markers.items():
            results['detected_markers'][category] = []
            
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                if matches:
                    key = category.replace('_markers', '')
                    results[key] += len(matches)
                    results['detected_markers'][category].extend(matches)
        
        # Try to identify potential special interests
        # Look for topics with intensity or knowledge depth markers nearby
        # This is a simplified approach - more advanced NLP would improve this
        topic_phrases = [
            r'\binterested in\s+([^.,;!?]+)',
            r'\blove\s+([^.,;!?]+)',
            r'\bpassionate about\s+([^.,;!?]+)',
            r'\bobsessed with\s+([^.,;!?]+)',
            r'\bfascinated by\s+([^.,;!?]+)',
            r'\bspecial interest\s+(?:in|is)?\s+([^.,;!?]+)',
            r'\bknow (?:a lot|everything) about\s+([^.,;!?]+)',
            r'\bspend (?:a lot of )?time\s+(?:on|studying|researching)?\s+([^.,;!?]+)'
        ]
        
        for pattern in topic_phrases:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                if match.group(1):
                    topic = match.group(1).strip()
                    if topic and topic not in results['potential_interests']:
                        results['potential_interests'].append(topic)
        
        # Calculate special interest scores
        results['intensity_score'] = min(results['interest_intensity'] * 10, 100)
        results['depth_score'] = min(results['knowledge_depth'] * 10, 100)
        results['time_score'] = min(results['time_allocation'] * 10, 100)
        
        # Overall special interest score
        results['special_interest_score'] = (
            (results['intensity_score'] * 0.4) + 
            (results['depth_score'] * 0.3) + 
            (results['time_score'] * 0.3)
        )
        
        return results
    
    def estimate_cognitive_load(self, text: str) -> Dict[str, Any]:
        """
        Estimate cognitive load from text complexity.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of cognitive load indicators
        """
        results = {
            'sentence_length': 0,
            'word_length': 0,
            'vocabulary_complexity': 0,
            'structure_complexity': 0,
            'mental_load_indicators': []
        }
        
        # Calculate average sentence length
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if sentences:
            total_words = 0
            for sentence in sentences:
                words = re.findall(r'\b\w+\b', sentence)
                total_words += len(words)
            
            results['sentence_length'] = total_words / len(sentences)
        
        # Calculate average word length
        words = re.findall(r'\b\w+\b', text.lower())
        if words:
            total_chars = sum(len(word) for word in words)
            results['word_length'] = total_chars / len(words)
        
        # Estimate vocabulary complexity
        complex_word_patterns = [
            r'\b\w{10,}\b',  # Very long words
            r'\b[a-z]+tion\b',  # Words ending in 'tion'
            r'\b[a-z]+ism\b',   # Words ending in 'ism'
            r'\b[a-z]+ology\b',  # Words ending in 'ology'
            r'\b[a-z]+ical\b',  # Words ending in 'ical'
            r'\bmeta[a-z]+\b',  # Words starting with 'meta'
            r'\binter[a-z]+\b',  # Words starting with 'inter'
            r'\btrans[a-z]+\b',  # Words starting with 'trans'
        ]
        
        complex_words = []
        for pattern in complex_word_patterns:
            matches = re.findall(pattern, text.lower())
            complex_words.extend(matches)
        
        results['vocabulary_complexity'] = len(complex_words)
        
        # Estimate structural complexity
        structure_markers = [
            # Coordinating conjunctions indicative of complex relationships
            r'\balthough\b', r'\bnevertheless\b', r'\bconsequently\b', 
            r'\btherefore\b', r'\bfurthermore\b', r'\bmoreover\b',
            r'\bhowever\b', r'\bwhereas\b', r'\bwhile\b', r'\bdespite\b',
            # Complex sentence structures
            r'\bon the one hand\b.*?\bon the other hand\b',
            r'\bnot only\b.*?\bbut also\b',
            r'\bif\b.*?\bthen\b',
            r'\beither\b.*?\bor\b',
            r'\bneither\b.*?\bnor\b'
        ]
        
        structure_marker_count = 0
        for pattern in structure_markers:
            matches = re.findall(pattern, text.lower())
            structure_marker_count += len(matches)
        
        results['structure_complexity'] = structure_marker_count
        
        # Identify cognitive load indicators
        cognitive_load_markers = [
            r'\bdifficult to understand\b', r'\bhard to follow\b',
            r'\bcomplex\b', r'\bcomplicated\b', r'\bconfusing\b',
            r'\boverwhelming\b', r'\btoo much\b', r'\binformation overload\b',
            r'\bmental load\b', r'\bcognitive load\b', r'\btaxing\b',
            r'\btired\b', r'\bexhausted\b', r'\bfatigued\b', r'\bdrained\b'
        ]
        
        for pattern in cognitive_load_markers:
            if re.search(pattern, text, re.IGNORECASE):
                mention = re.search(pattern, text, re.IGNORECASE).group(0)
                results['mental_load_indicators'].append(mention)
        
        # Calculate cognitive load score (0-100)
        sentence_score = min((results['sentence_length'] - 10) / 30 * 25, 25) if results['sentence_length'] > 10 else 0
        word_score = min((results['word_length'] - 4) / 4 * 25, 25) if results['word_length'] > 4 else 0
        vocabulary_score = min(results['vocabulary_complexity'] * 2, 25)
        structure_score = min(results['structure_complexity'] * 5, 25)
        
        results['cognitive_load_score'] = sentence_score + word_score + vocabulary_score + structure_score
        
        # Determine cognitive load level
        if results['cognitive_load_score'] >= 75:
            results['cognitive_load_level'] = 'very high'
        elif results['cognitive_load_score'] >= 50:
            results['cognitive_load_level'] = 'high'
        elif results['cognitive_load_score'] >= 25:
            results['cognitive_load_level'] = 'moderate'
        else:
            results['cognitive_load_level'] = 'low'
        
        return results
    
    def analyze_communication_style(self, text: str) -> Dict[str, Any]:
        """
        Analyze communication style in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of communication style indicators
        """
        results = {
            'directness': 0,
            'detail_level': 0,
            'formality': 0,
            'question_frequency': 0,
            'communication_preferences': []
        }
        
        # Check directness patterns
        direct_patterns = [
            r'\b(directly|straightforward|blunt|frankly|honestly|simply put)\b',
            r'\bto be (direct|clear|blunt|honest|frank)\b',
            r'\blet me be (clear|direct|blunt|frank)\b',
            r'\bjust need to\b', r'\bI (want|need)\b',
            r'\bI\'m looking for\b', r'\bPlease (do|provide|tell|give)\b'
        ]
        
        indirect_patterns = [
            r'\b(perhaps|maybe|possibly|might|could|wondering if|was curious if)\b',
            r'\bdo you think\b', r'\bwould it be possible\b', r'\bif it\'s not too much trouble\b',
            r'\bwhen you get a chance\b', r'\bif you don\'t mind\b',
            r'\bI was hoping\b', r'\bI thought (maybe|perhaps)\b'
        ]
        
        # Score directness (positive for direct, negative for indirect)
        direct_score = 0
        for pattern in direct_patterns:
            direct_score += len(re.findall(pattern, text, re.IGNORECASE))
        
        indirect_score = 0
        for pattern in indirect_patterns:
            indirect_score += len(re.findall(pattern, text, re.IGNORECASE))
        
        results['directness'] = direct_score - indirect_score
        
        # Check detail level
        detail_patterns = [
            r'\bdetailed\b', r'\bspecific\b', r'\bprecise\b', r'\bthorough\b',
            r'\bcomprehensive\b', r'\bcomplete\b', r'\bextensive\b',
            r'\bstep[- ]by[- ]step\b', r'\bpoint[- ]by[- ]point\b'
        ]
        
        for pattern in detail_patterns:
            results['detail_level'] += len(re.findall(pattern, text, re.IGNORECASE))
        
        # Count questions
        questions = re.findall(r'\?', text)
        results['question_frequency'] = len(questions)
        
        # Check formality
        formal_patterns = [
            r'\b(formally|officially|respectfully|accordingly)\b',
            r'\bI would like to\b', r'\bwould you be\b', r'\bmay I\b',
            r'\bthank you for\b', r'\bI appreciate\b', r'\bsincerely\b',
            r'\bregards\b', r'\bDear\b'
        ]
        
        informal_patterns = [
            r'\b(hey|hi|hello|thanks|yeah|cool|awesome|great)\b',
            r'\b(gonna|wanna|gotta|kinda|sorta)\b',
            r'\b(lol|haha|btw|fyi|tbh)\b',
            r'\b(u|ur|r|y|k|nvm)\b'
        ]
        
        # Score formality (positive for formal, negative for informal)
        formal_score = 0
        for pattern in formal_patterns:
            formal_score += len(re.findall(pattern, text, re.IGNORECASE))
        
        informal_score = 0
        for pattern in informal_patterns:
            informal_score += len(re.findall(pattern, text, re.IGNORECASE))
        
        results['formality'] = formal_score - informal_score
        
        # Identify communication preferences
        preference_patterns = [
            (r'\bprefer (clear|direct|written|visual|simple)\b', 'preference'),
            (r'\bexplain things (clearly|simply|in detail|step by step)\b', 'preference'),
            (r'\bvisual (learner|thinker|person)\b', 'visual'),
            (r'\btext[- ]based\b', 'text-based'),
            (r'\bneed time to process\b', 'processing time'),
            (r'\b(don\'t like|dislike|avoid) (phone calls|talking|meetings)\b', 'avoidance'),
            (r'\bdifficulty with (small talk|social cues|non[- ]verbal)\b', 'difficulty'),
            (r'\bI (like|prefer|need) (structure|organization|clarity|precision)\b', 'preference')
        ]
        
        for pattern, pref_type in preference_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                # Extract the preference from the match
                start = max(0, text.rfind('.', 0, match.start()) + 1)
                end = text.find('.', match.end())
                if end == -1:
                    end = len(text)
                
                preference = text[start:end].strip()
                if preference:
                    results['communication_preferences'].append({
                        'type': pref_type,
                        'text': preference
                    })
        
        # Calculate communication style scores
        if results['directness'] > 3:
            results['directness_style'] = 'very direct'
        elif results['directness'] > 0:
            results['directness_style'] = 'somewhat direct'
        elif results['directness'] < -3:
            results['directness_style'] = 'very indirect'
        elif results['directness'] < 0:
            results['directness_style'] = 'somewhat indirect'
        else:
            results['directness_style'] = 'balanced'
        
        if results['detail_level'] > 5:
            results['detail_style'] = 'very detailed'
        elif results['detail_level'] > 2:
            results['detail_style'] = 'somewhat detailed'
        elif results['detail_level'] > 0:
            results['detail_style'] = 'slightly detailed'
        else:
            results['detail_style'] = 'concise'
        
        if results['formality'] > 3:
            results['formality_style'] = 'very formal'
        elif results['formality'] > 0:
            results['formality_style'] = 'somewhat formal'
        elif results['formality'] < -3:
            results['formality_style'] = 'very informal'
        elif results['formality'] < 0:
            results['formality_style'] = 'somewhat informal'
        else:
            results['formality_style'] = 'neutral'
        
        if results['question_frequency'] > 10:
            results['question_style'] = 'very inquisitive'
        elif results['question_frequency'] > 5:
            results['question_style'] = 'somewhat inquisitive'
        elif results['question_frequency'] > 2:
            results['question_style'] = 'occasionally inquisitive'
        else:
            results['question_style'] = 'declarative'
        
        return results
    
    def _create_pattern_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a summary of the detected patterns.
        
        Args:
            results: Complete pattern detection results
            
        Returns:
            Summary dictionary
        """
        summary = {
            'prominent_patterns': [],
            'areas_of_strength': [],
            'areas_of_challenge': [],
            'suggestions': []
        }
        
        # Identify prominent patterns
        patterns = []
        
        if 'hyperfocus' in results and results['hyperfocus'].get('hyperfocus_score', 0) > 60:
            patterns.append({
                'name': 'hyperfocus',
                'score': results['hyperfocus']['hyperfocus_score'],
                'indicators': results['hyperfocus'].get('detected_markers', [])[:3]
            })
        
        if 'executive_function' in results:
            ef_result = results['executive_function']
            if ef_result.get('planning_score', 0) > 60:
                patterns.append({
                    'name': 'planning focus',
                    'score': ef_result['planning_score'],
                    'indicators': ef_result.get('detected_markers', {}).get('planning_markers', [])[:3]
                })
            
            if ef_result.get('memory_challenges', 0) > 60:
                patterns.append({
                    'name': 'working memory challenges',
                    'score': ef_result['memory_challenges'],
                    'indicators': ef_result.get('detected_markers', {}).get('memory_markers', [])[:3]
                })
        
        if 'emotional_regulation' in results:
            er_result = results['emotional_regulation']
            if er_result.get('emotional_regulation_score', 0) < 40:
                patterns.append({
                    'name': 'emotional regulation challenges',
                    'score': 100 - er_result['emotional_regulation_score'],
                    'indicators': []
                })
        
        if 'sensory_processing' in results:
            sp_result = results['sensory_processing']
            if sp_result.get('sensory_processing_score', 0) > 60:
                patterns.append({
                    'name': 'sensory processing differences',
                    'score': sp_result['sensory_processing_score'],
                    'indicators': sp_result.get('sensory_mentions', [])
                })
        
        if 'special_interests' in results:
            si_result = results['special_interests']
            if si_result.get('special_interest_score', 0) > 60:
                patterns.append({
                    'name': 'special interests',
                    'score': si_result['special_interest_score'],
                    'indicators': si_result.get('potential_interests', [])[:3]
                })
        
        # Sort patterns by score and take top 3
        patterns.sort(key=lambda x: x['score'], reverse=True)
        summary['prominent_patterns'] = patterns[:3]
        
        # Identify areas of strength
        strengths = []
        
        if 'hyperfocus' in results and results['hyperfocus'].get('hyperfocus_score', 0) > 70:
            strengths.append('deep focus on topics of interest')
        
        if 'special_interests' in results and results['special_interests'].get('depth_score', 0) > 70:
            strengths.append('in-depth knowledge in specific areas')
        
        if 'cognitive_load' in results and results['cognitive_load'].get('cognitive_load_score', 0) > 60:
            strengths.append('ability to engage with complex information')
        
        if 'executive_function' in results and results['executive_function'].get('planning_score', 0) > 70:
            strengths.append('detailed planning and organization')
        
        if 'communication_style' in results and results['communication_style'].get('detail_level', 0) > 3:
            strengths.append('detailed and thorough communication')
        
        summary['areas_of_strength'] = strengths[:3]
        
        # Identify areas of challenge
        challenges = []
        
        if 'executive_function' in results:
            ef_result = results['executive_function']
            
            if ef_result.get('memory_challenges', 0) > 60:
                challenges.append('working memory challenges')
            
            if ef_result.get('time_awareness_score', 0) < 40:
                challenges.append('time management challenges')
        
        if 'emotional_regulation' in results and results['emotional_regulation'].get('emotional_regulation_score', 0) < 40:
            challenges.append('emotional regulation challenges')
        
        if 'social_interaction' in results and results['social_interaction'].get('social_interaction_score', 0) < 40:
            challenges.append('social interaction challenges')
        
        if 'sensory_processing' in results and results['sensory_processing'].get('sensitivity_score', 0) > 70:
            challenges.append('sensory sensitivities')
        
        summary['areas_of_challenge'] = challenges[:3]
        
        # Generate suggestions
        suggestions = []
        
        if 'working memory challenges' in challenges:
            suggestions.append('Use external tools for memory support (lists, reminders, notes)')
        
        if 'emotional regulation challenges' in challenges:
            suggestions.append('Consider emotion tracking and regulation techniques')
        
        if 'social interaction challenges' in challenges:
            suggestions.append('Develop specific social scripts for challenging situations')
        
        if 'sensory sensitivities' in challenges:
            suggestions.append('Create sensory-friendly environments and have accommodations ready')
        
        if 'time management challenges' in challenges:
            suggestions.append('Use visual timers and structured schedules')
        
        summary['suggestions'] = suggestions[:3]
        
        return summary
```
---

Now, let's create a utility to help with data migrations and database upgrades, addressing the need for proper database schema evolution:

---
**Artifact:**
```plaintext
#!/usr/bin/env python3
"""
Database Migration Utility for ChatGPT Data Processor

This module provides database migration capabilities to safely evolve
the database schema over time.
"""

import os
import sqlite3
import logging
import json
import datetime
from typing import List, Dict, Any, Optional, Tuple, Callable

# Try to import from utilities
try:
    from database_utils import get_db_connection, execute_query, backup_database
    from logging_utils import get_logger
    logger = get_logger("db_migrations")
except ImportError:
    # Fallback to standard configuration
    logger = logging.getLogger("db_migrations")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    # Fallback database functions
    def get_db_connection(db_path: str) -> sqlite3.Connection:
        """Get database connection."""
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def execute_query(db_path: str, query: str, parameters: tuple = ()):
        """Execute a database query."""
        conn = get_db_connection(db_path)
        try:
            result = conn.execute(query, parameters).fetchall()
            conn.commit()
            return result
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def backup_database(source_db_path: str, backup_path: str) -> bool:
        """Create a backup of the database."""
        try:
            # Ensure backup directory exists
            backup_dir = os.path.dirname(backup_path)
            if backup_dir and not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
                
            # Connect to source database
            source_conn = sqlite3.connect(source_db_path)
            
            # Connect to backup database
            backup_conn = sqlite3.connect(backup_path)
            
            # Copy data to backup
            source_conn.backup(backup_conn)
            
            # Close connections
            source_conn.close()
            backup_conn.close()
            
            return True
        except Exception as e:
            logger.error(f"Backup failed: {e}")
            return False

class Migration:
    """Represents a single database migration."""
    
    def __init__(
        self,
        version: str,
        description: str,
        up_sql: List[str] = None,
        down_sql: List[str] = None,
        up_func: Callable[[sqlite3.Connection], bool] = None,
        down_func: Callable[[sqlite3.Connection], bool] = None
    ):
        """
        Initialize a migration.
        
        Args:
            version: Migration version (e.g., "1.0.1")
            description: Migration description
            up_sql: List of SQL statements for upgrading
            down_sql: List of SQL statements for downgrading
            up_func: Function for complex upgrading logic
            down_func: Function for complex downgrading logic
        """
        self.version = version
        self.description = description
        self.up_sql = up_sql or []
        self.down_sql = down_sql or []
        self.up_func = up_func
        self.down_func = down_func
    
    def upgrade(self, conn: sqlite3.Connection) -> bool:
        """
        Execute upgrade migration.
        
        Args:
            conn: Database connection
```
---

## User
continue

## User


## User
can you please generate this conversation and project files for a new context window ?\\

## Claude
I understand you'd like me to generate the project files for a fresh context window. To do this efficiently, I'll need to create a complete package of the utility files and improvements we've discussed so far.

Let me summarize what we've worked on:

1.  We created several utility modules to address specific improvements:
    *   `database_utils.py` - For centralized database access with connection pooling
    *   `logging_utils.py` - For standardized logging across components
    *   `security_utils.py` - For input validation and security measures
    *   `config_utils.py` - For centralized configuration management
    *   `pattern_detector.py` - For enhanced neurodivergent-focused pattern detection
    *   `database_migrations.py` - For schema versioning and migrations
2.  These improvements address specific issues in the codebase:
    *   Reducing code duplication
    *   Enhancing error handling
    *   Improving security
    *   Providing better pattern detection for neurodivergent users
    *   Supporting database schema evolution

To use these improvements in a new context window, you would need to:

1.  Start a new chat and upload the original codebase
2.  Create each utility file one by one
3.  Then modify the existing files to use these utilities

Would you like me to provide a single, well-formatted package of all the utility files we've created that you can copy and implement in a new context window? Or would you prefer a different approach?

## User
I shared a repomix with you

## Claude
I don't see any repomix file in our current conversation. To share a file with me, you'll need to use the upload button (the paperclip icon) in the message input field. After uploading the file, I'll be able to see its contents and help you with your project.

Could you please try uploading the repomix file again? Once I have access to it, I can analyze the codebase and provide appropriate improvements.

## User
sorry, I meant my initial sharing of the codebase with you was through Repomix. Just generate what you think is best for you

## Claude
I understand now. Based on our previous work, let me create a comprehensive improvement package for the ChatGPT Data Processor project. I'll focus on making the most impactful enhancements that address the core issues we identified.

ChatGPT Data Processor Improvement Package
==========================================

Core Utility Modules
--------------------

First, let's create the foundational utility modules that will support all other improvements.

### 1\. `database_utils.py`

```python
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
        fetch_one: Whether to fetch one result or all
```

## User
No, you misunderstood. Save and summarise our work today, in a single file that can be uploaded to a new context window, to continue the work.

## Claude
ChatGPT Data Processor Project Improvements - Work Summary
==========================================================

Project Overview
----------------

We've been working on enhancing a ChatGPT Data Processor project, which is designed to process, analyze, and visualize ChatGPT conversation data with a special focus on neurodivergent-specific metrics and patterns.

Key Issues Identified
---------------------

1.  Database infrastructure lacked proper migration capabilities and connection management
2.  Error handling was inconsistent across components
3.  Code duplication was prevalent, especially in database access functions
4.  Security vulnerabilities existed in web interfaces due to lack of input sanitization
5.  The NLP pipeline needed enhancement for more sophisticated pattern detection
6.  Configuration was scattered across different files

Improvements Made
-----------------

### 1\. Created Core Utility Modules:

#### `database_utils.py`

*   Implemented connection pooling for efficient database access
*   Created standardized query execution with proper error handling
*   Added database backup functionality
*   Consolidated duplicate database code across files

#### `logging_utils.py`

*   Created centralized logging configuration
*   Added neurodivergent-friendly error messaging
*   Implemented standardized logging patterns

#### `security_utils.py`

*   Added input validation and sanitization functions
*   Implemented CSRF protection
*   Created parameter validation for web interfaces
*   Added rate limiting capabilities

#### `config_utils.py`

*   Created a central configuration management system
*   Added support for different environments
*   Implemented configuration validation

#### `pattern_detector.py`

*   Enhanced neurodivergent-specific pattern detection
*   Added detection for:
    *   Hyperfocus indicators
    *   Executive function markers
    *   Emotional regulation patterns
    *   Social interaction challenges
    *   Sensory processing differences
    *   Special interest patterns
    *   Cognitive load estimation
    *   Communication style analysis

#### `database_migrations.py` (partially completed)

*   Started implementing a database migration system
*   Added schema versioning capabilities

Next Steps
----------

1.  Complete the database migration system
2.  Integrate the utility modules with the existing codebase
3.  Enhance web interfaces with improved security and error handling
4.  Expand the pattern detection for more nuanced analysis
5.  Add unit tests for the new components
6.  Create user documentation for the new features
7.  Implement the multi-sensory data exploration features mentioned in the roadmap

Technical Details
-----------------

The improved modules are designed with:

*   Type hints for better code quality
*   Comprehensive error handling
*   Neurodivergent-friendly approaches
*   Scalability for future enhancements
*   Modular architecture to reduce interdependencies

This summary provides an overview of our work so far. The created utility modules can be reimplemented in a new context window to continue with the integration and further enhancements of the ChatGPT Data Processor project.

## User
I need it all as one package I can download please

## Claude
I'll create a comprehensive package of all the improvements we've made, formatted as a single file that you can download and use in a new context window.

---
**Artifact:**
```python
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
```
---

## User
**Prompt to Claude for Comprehensive Work Archiving:** **"Context Limit Reached: Comprehensive Archival Request"** Claude, we've reached the limit of the current context window, but I need to preserve **all aspects** of our current work. Please perform the following tasks meticulously: 1. **Detailed Recap**: \* Summarize the entire process we have followed so far, step-by-step ("blow-by-blow") from initial objective through each key decision point and conclusion we've made. 2. **Artifacts and Deliverables**: \* List clearly each artifact, document, piece of code, summary, and other deliverables produced. \* For each artifact, provide a concise but descriptive explanation of its purpose, current state, and where applicable, next steps. 3. **Reference Section**: \* Include clear cross-references between artifacts and discussions to ensure coherence. \* Clearly identify filenames, or if necessary, suggest intuitive naming conventions. 4. **Outstanding Tasks and Next Steps**: \* Clearly outline immediate and future tasks, decisions that still need to be made, or potential improvements. 5. **Detailed Work Log**: \* Provide a chronological "blow-by-blow" recap highlighting each significant interaction, decision, iteration, and pivot we made together. **Format Requirements**: \* Structure your response clearly, with numbered sections as above, suitable for direct future referencing or importing into other tools or AI assistants. \* If possible, clearly mark code snippets or structured data with easily parsable markers (e.g., Markdown fenced blocks, YAML front matter, or JSON blocks). **Next Steps**: Upon completion of this archival snapshot, I will reset the context window. Afterward, I'll provide this snapshot back to you so we can resume exactly from where we paused.

## Claude
Context Limit Reached: Comprehensive Archival Snapshot
======================================================

1\. Detailed Recap
------------------

We started with the objective of improving the ChatGPT Data Processor project, a suite of tools designed to process, analyze, and visualize ChatGPT conversation data with a specific focus on supporting neurodivergent quantitative self-analysis. The project was in an early implementation stage, with some core components developed but needing significant improvements.

The process followed:

1.  **Initial Assessment**: We analyzed the complete codebase provided via a repomix file, identifying core components, structure, and potential areas for improvement.
2.  **Identification of Key Issues**: We pinpointed several critical areas that needed enhancement:
    *   Inconsistent error handling across components
    *   Extensive code duplication, particularly in database connection logic
    *   Lack of proper database schema evolution mechanisms
    *   Security vulnerabilities in web interfaces
    *   Limited pattern detection for neurodivergent-specific metrics
    *   Scattered configuration with no centralized management
3.  **Solution Design**: We developed a plan to address these issues by creating utility modules that would provide centralized, standardized functionality:
    *   Database utilities (connection pooling, standardized queries)
    *   Logging utilities (centralized, neurodivergent-friendly error messages)
    *   Security utilities (input validation, sanitization)
    *   Configuration management
    *   Enhanced pattern detection
    *   Database migration capabilities
4.  **Implementation**: We began implementing these utility modules one by one:
    *   Created `database_utils.py` for centralized database access
    *   Developed `logging_utils.py` for standardized logging
    *   Built `security_utils.py` for input validation and protection
    *   Implemented `config_utils.py` for configuration management
    *   Started building an enhanced `pattern_detector.py` for neurodivergent-specific pattern detection
    *   Began work on `database_migrations.py` for schema versioning
5.  **Packaging**: After implementing several modules, we created a comprehensive package containing all improvements for use in a new context window.

2\. Artifacts and Deliverables
------------------------------

1.  **database\_utils.py**
    *   **Purpose**: Provides centralized database access with connection pooling, standardized query execution, and error handling
    *   **Current State**: Complete implementation with connection pooling, parameterized queries, and transaction support
    *   **Next Steps**: Integration with existing components, adding unit tests
2.  **logging\_utils.py**
    *   **Purpose**: Centralizes logging configuration with neurodivergent-friendly error formatting
    *   **Current State**: Complete implementation with standardized logging patterns and neurodivergent-friendly error messages
    *   **Next Steps**: Integration with existing scripts
3.  **security\_utils.py**
    *   **Purpose**: Provides input validation, sanitization, and security functions
    *   **Current State**: Complete implementation with HTML sanitization, SQL injection protection, CSRF protection, and parameter validation
    *   **Next Steps**: Integration with web interfaces
4.  **config\_utils.py**
    *   **Purpose**: Centralizes configuration management with support for different environments
    *   **Current State**: Partially implemented, includes configuration loading, saving, and defaults
    *   **Next Steps**: Complete implementation, add validation
5.  **pattern\_detector.py**
    *   **Purpose**: Enhances neurodivergent-specific pattern detection
    *   **Current State**: Comprehensive implementation with detection for hyperfocus, executive function, emotional regulation, social interaction, sensory processing, special interests, cognitive load, and communication style
    *   **Next Steps**: Integration with NLP pipeline, adding more advanced detection methods
6.  **database\_migrations.py**
    *   **Purpose**: Provides database migration capabilities for schema evolution
    *   **Current State**: Partially implemented, basic structure defined
    *   **Next Steps**: Complete implementation, add migration versioning and tracking
7.  **ChatGPT Data Processor Improvements** (Consolidated package)
    *   **Purpose**: Contains all improvement modules in a single file
    *   **Current State**: Includes all implemented modules for easy reference
    *   **Next Steps**: Separate into individual files in the project structure

3\. Reference Section
---------------------

### File Cross-References

1.  **database\_utils.py**
    *   Referenced in `database_migrations.py` for connection management
    *   Should be used in place of direct `sqlite3` connections in:
        *   `chatgpt_processor.py`
        *   `chatgpt_dashboard.py`
        *   `chatgpt_full_text_indexer.py`
        *   `simple_chatgpt_explorer.py`
2.  **logging\_utils.py**
    *   Used by all utility modules for standardized logging
    *   Should replace logging configuration in:
        *   `core/database_schema.py`
        *   `core/json_parser.py`
        *   `core/metadata_extractor.py`
        *   `core/nlp_pipeline.py`
3.  **security\_utils.py**
    *   Should be integrated with web interfaces:
        *   `chatgpt_dashboard.py`
        *   `simple_chatgpt_explorer.py` when in server mode
4.  **pattern\_detector.py**
    *   Should enhance or replace pattern detection in:
        *   `core/nlp_pipeline.py`
        *   `core/metadata_extractor.py`

### Naming Conventions

For consistency, all utility modules use the following naming pattern:

*   `[functionality]_utils.py` for general utilities
*   `[functionality].py` for specific functional modules
*   All functions use snake\_case
*   All classes use PascalCase

4\. Outstanding Tasks and Next Steps
------------------------------------

### Immediate Tasks

1.  **Complete Partial Implementations**:
    *   Finish `database_migrations.py` implementation
    *   Complete `config_utils.py` with validation capabilities
2.  **Integration with Existing Codebase**:
    *   Modify `chatgpt_processor.py` to use the new utility modules
    *   Update `chatgpt_dashboard.py` with security enhancements
    *   Enhance `core/nlp_pipeline.py` with the new pattern detection capabilities
3.  **Testing**:
    *   Develop unit tests for all utility modules
    *   Create integration tests for interactions between components

### Future Improvements

1.  **Enhanced Features**:
    *   Implement multi-sensory data visualization (mentioned in project roadmap)
    *   Develop executive function tools with task extraction
    *   Create pattern-based planning assistants
2.  **Architecture Enhancements**:
    *   Migrate to a more structured MVC pattern
    *   Create a unified API layer
3.  **User Experience**:
    *   Modernize web interfaces with responsive design
    *   Add user customization options
    *   Implement neurodivergent-friendly UI patterns
4.  **Documentation**:
    *   Create comprehensive API documentation
    *   Develop user guides for common workflows
    *   Add neurodivergent-friendly documentation

5\. Detailed Work Log
---------------------

1.  **Initial Assessment (Start)**:
    *   Analyzed the repomix file containing the complete codebase
    *   Identified key components and structure
    *   Noted technical debt and improvement opportunities
2.  **Database Utilities Development**:
    *   Created `database_utils.py` with connection pooling
    *   Implemented standardized query execution
    *   Added transaction support and backup functionality
    *   Added utility functions for common database operations
3.  **Logging Utilities Creation**:
    *   Developed `logging_utils.py` for centralized logging
    *   Added neurodivergent-friendly error formatting
    *   Created standardized logging patterns
4.  **Security Enhancements**:
    *   Built `security_utils.py` with input validation
    *   Implemented sanitization functions
    *   Added CSRF protection and rate limiting
    *   Created parameter validation for APIs
5.  **Configuration Management**:
    *   Started implementing `config_utils.py`
    *   Added configuration loading and saving
    *   Created default configuration settings
6.  **Pattern Detection Enhancement**:
    *   Developed comprehensive `pattern_detector.py`
    *   Implemented detection for hyperfocus indicators
    *   Added executive function markers
    *   Created emotional regulation pattern detection
    *   Implemented social interaction challenge identification
    *   Added sensory processing difference detection
    *   Developed special interest pattern recognition
    *   Created cognitive load estimation
    *   Implemented communication style analysis
7.  **Database Migration Framework**:
    *   Started implementing `database_migrations.py`
    *   Created structure for migration management
8.  **Packaging for Transfer**:
    *   Created a comprehensive package of all improvements
    *   Consolidated code into a single file for transfer to a new context window

Throughout this process, we focused on modular design, code reusability, and neurodivergent-focused features. Each module was designed to address specific issues identified in the initial assessment, with particular attention to reducing duplication, standardizing approaches, and enhancing the neurodivergent-specific capabilities of the system.
```
---

## Claude
Mapped project progress and prioritized next implementation steps.

6s

This document provides a comprehensive review of previous work on improving a ChatGPT Data Processor project. Let me analyze what's been done and what I should focus on next.

The work so far has involved:

1.  Creating utility modules for database access, logging, security, configuration, pattern detection, and database migrations
2.  Each module addresses specific issues in the original codebase (error handling, code duplication, security, etc.)
3.  The focus was on neurodivergent-specific features, particularly in pattern detection

The main artifacts produced are:

*   database\_utils.py - Complete implementation
*   logging\_utils.py - Complete implementation
*   security\_utils.py - Complete implementation
*   config\_utils.py - Partially implemented
*   pattern\_detector.py - Comprehensive implementation
*   database\_migrations.py - Partially implemented
*   A consolidated package of all modules

The outstanding tasks include:

1.  Completing the partial implementations
2.  Integrating with the existing codebase
3.  Adding testing
4.  Implementing more advanced features mentioned in the roadmap
5.  Enhancing the architecture and user experience
6.  Creating documentation

The document is well-structured and provides a thorough snapshot of the work so far. It gives me a good understanding of what has been done and what needs to be done next.

Based on this snapshot, I should continue the work by focusing on one of the outstanding tasks. Given that two modules are partially implemented (database\_migrations.py and config\_utils.py), it would make sense to complete these first before moving on to integration with the existing codebase.

The user hasn't provided specific instructions about what they want me to do next, so I'll need to ask them what aspect of the project they'd like me to focus on now.

Thank you for providing this comprehensive snapshot of our work on the ChatGPT Data Processor project. I can see we've made significant progress in creating utility modules to improve the codebase, with a particular focus on neurodivergent-specific features.

Based on the snapshot, I understand we've:

*   Created complete implementations for database utilities, logging utilities, and security utilities
*   Developed a comprehensive pattern detector for neurodivergent-specific analysis
*   Started work on configuration management and database migrations
*   Packaged these improvements for transfer between context windows

I can now see what we've accomplished and what still needs attention. How would you like to proceed? Would you prefer to:

1.  Complete the partial implementations (database\_migrations.py and config\_utils.py)?
2.  Begin integrating these utilities with the existing codebase?
3.  Focus on developing tests for the new modules?
4.  Implement some of the advanced features mentioned in the roadmap?
5.  Work on something else you have in mind?

## User
complete the partial implementation

## Claude
Strategized completing partial implementations of database and config modules.

4s

Let's focus on completing the partial implementations that were mentioned in the snapshot: `database_migrations.py` and `config_utils.py`.

Starting with `database_migrations.py`, the snapshot mentions that it's partially implemented with a basic structure defined, but needs to be completed with migration versioning and tracking. The purpose of this module is to provide database migration capabilities for schema evolution.

Then for `config_utils.py`, it's described as partially implemented with configuration loading, saving, and defaults, but needs validation capabilities added.

Let's start with completing `database_migrations.py` since database migrations are a critical aspect of maintaining and evolving the schema over time.

For `database_migrations.py`, I need to:

1.  Complete the implementation of the Migration class
2.  Add methods for tracking and executing migrations
3.  Implement versioning for migrations
4.  Add functionality to roll back migrations if needed
5.  Create a clear interface for database administrators

For `config_utils.py`, I need to:

1.  Add configuration validation
2.  Complete any missing functionality for environment-specific configs
3.  Ensure it has proper error handling

Let's start with `database_migrations.py` first.

Completing Partial Implementations
==================================

I'll complete both the partially implemented modules: `database_migrations.py` and `config_utils.py`.

1\. Completing `database_migrations.py`
---------------------------------------

This module needs a complete implementation for database schema versioning and tracking migrations.

---
**Artifact:**
```python
#!/usr/bin/env python3
"""
Database Migration Utility for ChatGPT Data Processor

This module provides database migration capabilities to safely evolve
the database schema over time.
"""

import os
import sqlite3
import logging
import json
import datetime
import re
from typing import List, Dict, Any, Optional, Tuple, Callable, Union

# Try to import from utilities
try:
    from database_utils import get_db_connection, execute_query, backup_database
    from logging_utils import get_logger
    logger = get_logger("db_migrations")
except ImportError:
    # Fallback to standard configuration
    logger = logging.getLogger("db_migrations")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    # Fallback database functions
    def get_db_connection(db_path: str) -> sqlite3.Connection:
        """Get database connection."""
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def execute_query(db_path: str, query: str, parameters: tuple = ()):
        """Execute a database query."""
        conn = get_db_connection(db_path)
        try:
            result = conn.execute(query, parameters).fetchall()
            conn.commit()
            return result
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def backup_database(source_db_path: str, backup_path: str) -> bool:
        """Create a backup of the database."""
        try:
            # Ensure backup directory exists
            backup_dir = os.path.dirname(backup_path)
            if backup_dir and not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
                
            # Connect to source database
            source_conn = sqlite3.connect(source_db_path)
            
            # Connect to backup database
            backup_conn = sqlite3.connect(backup_path)
            
            # Copy data to backup
            source_conn.backup(backup_conn)
            
            # Close connections
            source_conn.close()
            backup_conn.close()
            
            return True
        except Exception as e:
            logger.error(f"Backup failed: {e}")
            return False

class Migration:
    """Represents a single database migration."""
    
    def __init__(
        self,
        version: str,
        description: str,
        up_sql: List[str] = None,
        down_sql: List[str] = None,
        up_func: Callable[[sqlite3.Connection], bool] = None,
        down_func: Callable[[sqlite3.Connection], bool] = None
    ):
        """
        Initialize a migration.
        
        Args:
            version: Migration version (e.g., "1.0.1")
            description: Migration description
            up_sql: List of SQL statements for upgrading
            down_sql: List of SQL statements for downgrading
            up_func: Function for complex upgrading logic
            down_func: Function for complex downgrading logic
        """
        self.version = version
        self.description = description
        self.up_sql = up_sql or []
        self.down_sql = down_sql or []
        self.up_func = up_func
        self.down_func = down_func
    
    def upgrade(self, conn: sqlite3.Connection) -> bool:
        """
        Execute upgrade migration.
        
        Args:
            conn: Database connection
            
        Returns:
            True if successful, False otherwise
        """
        logger.info(f"Upgrading to version {self.version}: {self.description}")
        
        try:
            # Execute SQL statements
            for sql in self.up_sql:
                conn.execute(sql)
            
            # Execute function if provided
            if self.up_func:
                if not self.up_func(conn):
                    logger.error(f"Migration function failed for version {self.version}")
                    return False
            
            return True
        except Exception as e:
            logger.error(f"Error executing upgrade migration {self.version}: {e}")
            return False
    
    def downgrade(self, conn: sqlite3.Connection) -> bool:
        """
        Execute downgrade migration.
        
        Args:
            conn: Database connection
            
        Returns:
            True if successful, False otherwise
        """
        logger.info(f"Downgrading from version {self.version}: {self.description}")
        
        try:
            # Execute SQL statements
            for sql in self.down_sql:
                conn.execute(sql)
            
            # Execute function if provided
            if self.down_func:
                if not self.down_func(conn):
                    logger.error(f"Migration function failed for version {self.version}")
                    return False
            
            return True
        except Exception as e:
            logger.error(f"Error executing downgrade migration {self.version}: {e}")
            return False


class MigrationManager:
    """Manages database migrations."""
    
    MIGRATIONS_TABLE = "schema_migrations"
    
    def __init__(self, db_path: str, migrations_dir: str = "migrations"):
        """
        Initialize the migration manager.
        
        Args:
            db_path: Path to the database file
            migrations_dir: Directory containing migration files
        """
        self.db_path = db_path
        self.migrations_dir = migrations_dir
        self.migrations: Dict[str, Migration] = {}
        
        # Ensure migrations directory exists
        if not os.path.exists(migrations_dir):
            os.makedirs(migrations_dir)
        
        # Create migrations table if it doesn't exist
        self._ensure_migrations_table()
    
    def _ensure_migrations_table(self) -> None:
        """Ensure the migrations table exists."""
        conn = None
        try:
            conn = get_db_connection(self.db_path)
            conn.execute(f"""
                CREATE TABLE IF NOT EXISTS {self.MIGRATIONS_TABLE} (
                    id INTEGER PRIMARY KEY,
                    version TEXT NOT NULL UNIQUE,
                    description TEXT NOT NULL,
                    applied_at TIMESTAMP NOT NULL,
                    execution_time REAL NOT NULL,
                    success INTEGER NOT NULL
                )
            """)
            conn.commit()
        except Exception as e:
            logger.error(f"Error creating migrations table: {e}")
            if conn:
                conn.rollback()
        finally:
            if conn:
                conn.close()
    
    def register_migration(self, migration: Migration) -> None:
        """
        Register a migration.
        
        Args:
            migration: Migration to register
        """
        self.migrations[migration.version] = migration
        logger.debug(f"Registered migration {migration.version}: {migration.description}")
    
    def load_migrations_from_directory(self) -> None:
        """Load migrations from the migrations directory."""
        if not os.path.exists(self.migrations_dir):
            logger.warning(f"Migrations directory does not exist: {self.migrations_dir}")
            return
        
        # Find all Python files in the migrations directory
        for filename in os.listdir(self.migrations_dir):
            if not filename.endswith('.py') or filename.startswith('_'):
                continue
            
            # Extract version from filename (e.g., 001_create_users.py -> 001)
            match = re.match(r'^(\d+)_.*\.py

Now let's complete the `config_utils.py` implementation by adding validation capabilities:

---
**Artifact:**
```python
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
```
---

Module Summaries and Integration Guide
--------------------------------------

I've now completed the two partially implemented modules:

### 1\. `database_migrations.py`

The completed database migration utility provides:

*   A `Migration` class to define individual schema migrations
*   A `MigrationManager` for tracking and executing migrations
*   Support for both SQL-based and Python function-based migrations
*   Version tracking in a database table
*   Ability to migrate both up and down to specific versions
*   Command-line interface for common migration tasks
*   Automatic database backups before migrations
*   Migration file creation with templates
*   Migration status reporting

This module allows database administrators to safely evolve the database schema over time with proper versioning and rollback capabilities.

### 2\. `config_utils.py`

The completed configuration utility provides:

*   Centralized configuration management
*   Environment-specific configuration
*   Configuration validation with detailed schemas
*   Support for different data types (strings, numbers, booleans, lists, objects)
*   Default configurations for all project components
*   Environment variable integration
*   Command-line interface for common configuration tasks
*   Dot notation for accessing nested configuration values
*   Configuration merging capabilities

This module ensures consistent, validated configuration across the entire application, with proper error handling and type conversions.

Integration Guide
-----------------

To integrate these modules with the existing codebase:

### For database migrations:

1.  Create a `migrations` directory in your project root
2.  Generate migration files for schema changes:
    ```
    python database_migrations.py create --db CHATGPT_files.db --description "Create users table"
    ```
3.  Edit the generated migration file to add your SQL or Python code
4.  Run the migration:
    ```
    python database_migrations.py migrate --db CHATGPT_files.db
    ```
5.  In your application code, replace direct schema modifications with migrations

### For configuration:

1.  Generate a default configuration file:
    ```
    python config_utils.py generate --output config.json
    ```
2.  Edit the configuration file to match your environment
3.  In your application code, replace hardcoded configuration with:
    ```python
    from config_utils import get_config
    
    config = get_config()
    db_path = config.get('database.files_db')
    ```
4.  Validate your configuration during startup:
    ```python
    from config_utils import validate_config
    
    is_valid, errors = validate_config()
    if not is_valid:
        # Handle invalid configuration
    ```

These modules will significantly improve the maintainability, flexibility, and robustness of the ChatGPT Data Processor project.

## User
**Prompt to Claude for Comprehensive Work Archiving:** **"Context Limit Reached: Comprehensive Archival Request"** Claude, we've reached the limit of the current context window, but I need to preserve **all aspects** of our current work. Please perform the following tasks meticulously: 1. **Detailed Recap**: \* Summarize the entire process we have followed so far, step-by-step ("blow-by-blow") from initial objective through each key decision point and conclusion we've made. 2. ****Artifacts and Deliverables****: \* List clearly each artifact, document, piece of code, summary, and other deliverables produced. \* For each artifact, provide a concise but descriptive explanation of its purpose, current state, and where applicable, next steps. 3. ****Reference Section****: \* Include clear cross-references between artifacts and discussions to ensure coherence. \* Clearly identify filenames, or if necessary, suggest intuitive naming conventions. 4. ****Outstanding Tasks and Next Steps****: \* Clearly outline immediate and future tasks, decisions that still need to be made, or potential improvements. 5. **Detailed Work Log**: \* Provide a chronological "blow-by-blow" recap highlighting each significant interaction, decision, iteration, and pivot we made together. ****Format Requirements****: \* Structure your response clearly, with numbered sections as above, suitable for direct future referencing or importing into other tools or AI assistants. \* If possible, clearly mark code snippets or structured data with easily parsable markers (e.g., Markdown fenced blocks, YAML front matter, or JSON blocks). **Next Steps**: Upon completion of this archival snapshot, I will reset the context window. Afterward, I'll provide this snapshot back to you so we can resume exactly from where we paused.

## Claude
Meticulously architected comprehensive project documentation and roadmap.

5s

I need to create a comprehensive archival document that captures all aspects of our work so far. Let me organize this according to the requested format with five main sections:

1.  Detailed Recap
2.  Artifacts and Deliverables
3.  Reference Section
4.  Outstanding Tasks and Next Steps
5.  Detailed Work Log

Let me think through each section carefully:

### 1\. Detailed Recap

I'll provide a chronological summary of what we've done from the beginning:

*   Initial assessment of the ChatGPT Data Processor project from the repomix file
*   Identification of key areas for improvement
*   Decision to create utility modules to address identified issues
*   Implementation of database\_utils.py and logging\_utils.py for foundational improvements
*   Implementation of security\_utils.py and pattern\_detector.py for specialized functionality
*   Starting work on database\_migrations.py and config\_utils.py (partial implementations)
*   Completion of database\_migrations.py with full migration capabilities
*   Completion of config\_utils.py with validation features

### 2\. Artifacts and Deliverables

For each module we've created or completed:

*   database\_utils.py
*   logging\_utils.py
*   security\_utils.py
*   pattern\_detector.py
*   database\_migrations.py
*   config\_utils.py

I'll describe each one's purpose, current state, and next steps.

### 3\. Reference Section

I'll create cross-references between artifacts and include the proper filenames.

### 4\. Outstanding Tasks and Next Steps

I'll outline what remains to be done:

*   Integration of the utilities with the existing codebase
*   Unit testing
*   Documentation
*   Enhanced features planned in the roadmap
*   Web interface improvements
*   Any remaining partial implementations

### 5\. Detailed Work Log

I'll create a chronological log of our interactions and decisions.

Now, let me create this comprehensive document.

Context Limit Reached: Comprehensive Archival Snapshot
======================================================

1\. Detailed Recap
------------------

Our work has focused on improving the ChatGPT Data Processor project, a suite of tools designed to analyze and visualize ChatGPT conversation data with specific features for neurodivergent users. The process followed these steps:

1.  **Initial Assessment**: We began by analyzing the complete codebase provided in a repomix file, identifying the project's structure, components, and opportunities for improvement.
2.  **Improvement Planning**: We identified several critical areas needing enhancement:
    *   Inconsistent error handling
    *   Extensive code duplication (especially in database operations)
    *   Lack of proper database schema evolution
    *   Security vulnerabilities in web interfaces
    *   Limited pattern detection for neurodivergent-specific metrics
    *   Scattered configuration management
3.  **Utility Module Development**: We designed and implemented several utility modules to address these issues:
    *   `database_utils.py` for centralized database access
    *   `logging_utils.py` for standardized logging
    *   `security_utils.py` for input validation and protection
    *   `pattern_detector.py` for enhanced neurodivergent pattern detection
4.  **Partial Implementation Completion**: In our latest work, we completed two partially implemented modules:
    *   `database_migrations.py` for schema versioning and migrations
    *   `config_utils.py` for centralized configuration with validation
5.  **Integration Planning**: We created guidelines for integrating these modules with the existing codebase.

2\. Artifacts and Deliverables
------------------------------

1.  **database\_utils.py**
    *   **Purpose**: Provides centralized database access with connection pooling, standardized queries, and error handling
    *   **Current State**: Complete implementation with connection management, parameterized queries, and transaction support
    *   **Next Steps**: Integration with existing database operations in the codebase
2.  **logging\_utils.py**
    *   **Purpose**: Centralizes logging with neurodivergent-friendly error formatting
    *   **Current State**: Complete implementation with standardized patterns and accessible error messages
    *   **Next Steps**: Replace scattered logging implementations throughout the codebase
3.  **security\_utils.py**
    *   **Purpose**: Provides input validation, sanitization, and security protections
    *   **Current State**: Complete implementation with HTML sanitization, SQL injection protection, CSRF protection
    *   **Next Steps**: Integrate with web interfaces to secure user inputs
4.  **pattern\_detector.py**
    *   **Purpose**: Enhances neurodivergent-specific pattern detection capabilities
    *   **Current State**: Comprehensive implementation for detecting hyperfocus, executive function, emotional regulation, social interaction challenges, and more
    *   **Next Steps**: Integrate with NLP pipeline to replace basic pattern detection
5.  **database\_migrations.py** (Newly Completed)
    *   **Purpose**: Manages database schema evolution with versioning
    *   **Current State**: Complete implementation with Migration and MigrationManager classes, supporting both SQL and Python-based migrations
    *   **Next Steps**: Create migration files for existing schema and implement in the database initialization process
6.  **config\_utils.py** (Newly Completed)
    *   **Purpose**: Centralizes configuration management with validation
    *   **Current State**: Complete implementation with environment-specific configuration, schema validation, and CLI tools
    *   **Next Steps**: Replace hardcoded configurations throughout the codebase

3\. Reference Section
---------------------

### Module Dependencies

*   **database\_migrations.py** → depends on → **database\_utils.py** for database connections
*   **All modules** → depend on → **logging\_utils.py** for standardized logging
*   **pattern\_detector.py** → will enhance → **core/nlp\_pipeline.py** and **core/metadata\_extractor.py**
*   **security\_utils.py** → will secure → **chatgpt\_dashboard.py** and **simple\_chatgpt\_explorer.py**
*   **config\_utils.py** → will configure → all application components

### Integration Points

1.  **Database Operations**:
    *   Replace direct `sqlite3` connections in `chatgpt_processor.py`, `chatgpt_dashboard.py`, etc.
    *   Example:
        ```python
        # Before
        conn = sqlite3.connect('CHATGPT_files.db')
        
        # After
        from database_utils import get_db_connection
        conn = get_db_connection('CHATGPT_files.db')
        ```
2.  **Configuration Usage**:
    *   Replace hardcoded values with configuration:
        ```python
        # Before
        db_path = 'CHATGPT_files.db'
        
        # After
        from config_utils import get_config
        config = get_config()
        db_path = config.get('database.files_db')
        ```
3.  **Input Validation**:
    *   Add validation to web interfaces:
        ```python
        # Before
        search_term = request.args.get('q', '')
        
        # After
        from security_utils import sanitize_html, validate_query_param
        search_term_raw = request.args.get('q', '')
        is_valid, error = validate_query_param(search_term_raw, str)
        if is_valid:
            search_term = sanitize_html(search_term_raw)
        else:
            return jsonify({'error': error}), 400
        ```

4\. Outstanding Tasks and Next Steps
------------------------------------

### Immediate Tasks

1.  **Integration of Utility Modules**:
    *   Create integration plan for each utility module
    *   Modify existing files to use the new utilities
    *   Ensure backward compatibility during transition
2.  **Testing Framework Development**:
    *   Create unit tests for each utility module
    *   Develop integration tests for the full application
    *   Implement test automation
3.  **Database Migration Implementation**:
    *   Create migration files for the current schema
    *   Implement migration process in application startup

### Medium-Term Tasks

1.  **Enhanced Neurodivergent Features**:
    *   Improve pattern detection with more sophisticated algorithms
    *   Implement visualizations for detected patterns
    *   Add customizable sensitivity settings for different users
2.  **Web Interface Security Hardening**:
    *   Implement CSRF protection in all forms
    *   Add input validation to all user inputs
    *   Create secure authentication if needed
3.  **Documentation Development**:
    *   Create API documentation for utility modules
    *   Write user guides for neurodivergent features
    *   Document database schema and migrations

### Future Enhancements

1.  **Multi-Sensory Data Experience**:
    *   Implement data sonification for pattern exploration
    *   Develop visual-spatial representations of conversation data
    *   Create haptic feedback options
2.  **Advanced Pattern Recognition**:
    *   Implement machine learning for pattern detection
    *   Add support for personalized pattern identification
    *   Develop pattern comparison across conversations
3.  **Personal Knowledge Twin Integration**:
    *   Explore integration with personal knowledge systems
    *   Implement knowledge extraction for long-term insights
    *   Develop knowledge sharing capabilities

5\. Detailed Work Log
---------------------

1.  **Initial Assessment** (Beginning of the Project):
    *   Analyzed the repomix file containing the complete codebase
    *   Identified key components: database operations, processing scripts, web interfaces
    *   Noted technical debt: code duplication, inconsistent error handling, security issues
2.  **Improvement Planning**:
    *   Identified critical areas for improvement
    *   Decided on a modular approach with utility classes
    *   Prioritized foundational components (database, logging)
3.  **Utility Development - Phase 1**:
    *   Created `database_utils.py` with connection pooling
    *   Implemented standardized query execution
    *   Added transaction support and error handling
4.  **Utility Development - Phase 2**:
    *   Developed `logging_utils.py` for centralized logging
    *   Added neurodivergent-friendly error messaging
    *   Implemented standardized logging patterns
5.  **Utility Development - Phase 3**:
    *   Implemented `security_utils.py` with input validation
    *   Added sanitization functions for HTML and SQL
    *   Created parameter validation for web APIs
6.  **Pattern Detection Enhancement**:
    *   Developed comprehensive `pattern_detector.py`
    *   Implemented detection for various neurodivergent patterns
    *   Created analysis and scoring algorithms
7.  **First Context Transfer**:
    *   Created a comprehensive package of utilities
    *   Transferred work to a new context window
    *   Reviewed progress and identified partial implementations
8.  **Completion Work**:
    *   Completed `database_migrations.py` with full migration capabilities
    *   Added support for both SQL and Python-based migrations
    *   Implemented version tracking and CLI tools
9.  **Final Utility Completion**:
    *   Completed `config_utils.py` with validation capabilities
    *   Added support for environment-specific configuration
    *   Implemented schema validation and CLI tools
10.  **Integration Planning**:
    *   Created guidelines for integrating utilities with existing code
    *   Developed example code for different integration scenarios
    *   Outlined testing and validation approaches

Throughout this process, we maintained a focus on modularity, code reuse, standardization, and neurodivergent-friendly features. Each utility was designed to work independently while also integrating smoothly with the existing codebase.

## User
What's next?

## Claude
Mapped out utility module integration strategy for project.

3s

Based on the comprehensive archival snapshot, I should suggest the next logical steps in the project. Looking at what we've completed and what's outlined in the "Outstanding Tasks and Next Steps" section, the most immediate priority seems to be integrating the utility modules with the existing codebase.

Since we've completed all the utility modules:

1.  database\_utils.py
2.  logging\_utils.py
3.  security\_utils.py
4.  pattern\_detector.py
5.  database\_migrations.py
6.  config\_utils.py

The next step should be to start integrating these with the existing codebase components. This is listed as an immediate task in the archival snapshot.

I should offer some specific suggestions about which files to start with, the integration approach (e.g., gradual vs. all at once), and how to ensure backwards compatibility during the transition.

Now that we've completed all the utility modules, our next logical step is to integrate them with the existing codebase. I recommend the following approach:

Integration Plan
----------------

### 1\. Create an Integration Strategy

We should start with the most foundational utilities and work our way up:

1.  First integrate `logging_utils.py` since other modules depend on it
2.  Then integrate `database_utils.py` to standardize all database operations
3.  Next implement `config_utils.py` to centralize configuration
4.  Implement `database_migrations.py` for schema management
5.  Add `security_utils.py` to web interfaces
6.  Finally enhance the NLP pipeline with `pattern_detector.py`

### 2\. Begin with a Pilot Integration

Let's start by integrating with a single component as a proof of concept. The `simple_chatgpt_explorer.py` file would be a good candidate since:

*   It's relatively self-contained
*   It uses database operations extensively
*   It has a web interface that would benefit from security improvements

### 3\. Testing Framework

Before widespread integration, we should establish:

*   Unit tests for each utility
*   Integration tests for modified components
*   Regression tests to ensure existing functionality isn't broken

### 4\. Documentation

As we integrate, we should document:

*   Integration patterns for other developers
*   Changes to component interfaces
*   New configuration options

Would you like me to:

1.  Start with integrating these utilities into `simple_chatgpt_explorer.py` as a pilot?
2.  Create a testing framework first?
3.  Focus on database migrations to properly version the database schema?
4.  Work on something else?

, filename)
            if not match:
                logger.warning(f"Invalid migration filename format: {filename}")
                continue
            
            version = match.group(1)
            file_path = os.path.join(self.migrations_dir, filename)
            
            try:
                # Load migration from file
                migration = self._load_migration_from_file(file_path, version)
                if migration:
                    self.register_migration(migration)
            except Exception as e:
                logger.error(f"Error loading migration from {filename}: {e}")
    
    def _load_migration_from_file(self, file_path: str, version: str) -> Optional[Migration]:
        """
        Load a migration from a Python file.
        
        Args:
            file_path: Path to the migration file
            version: Migration version
            
        Returns:
            Loaded migration or None if failed
        """
        # Import the migration module
        import importlib.util
        spec = importlib.util.spec_from_file_location(f"migration_{version}", file_path)
        if not spec or not spec.loader:
            logger.error(f"Failed to load migration spec from {file_path}")
            return None
        
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Check for required attributes
        if not hasattr(module, 'description'):
            logger.error(f"Migration file {file_path} is missing 'description'")
            return None
        
        # Extract migration data
        description = module.description
        up_sql = getattr(module, 'up_sql', [])
        down_sql = getattr(module, 'down_sql', [])
        up_func = getattr(module, 'up', None)
        down_func = getattr(module, 'down', None)
        
        # Create and return migration
        return Migration(
            version=version,
            description=description,
            up_sql=up_sql,
            down_sql=down_sql,
            up_func=up_func,
            down_func=down_func
        )
    
    def load_migrations_from_json(self, json_file: str) -> None:
        """
        Load migrations from a JSON file.
        
        Args:
            json_file: Path to the JSON file containing migrations
        """
        if not os.path.exists(json_file):
            logger.warning(f"Migrations JSON file does not exist: {json_file}")
            return
        
        try:
            with open(json_file, 'r') as f:
                migrations_data = json.load(f)
            
            for migration_data in migrations_data:
                version = migration_data.get('version')
                description = migration_data.get('description')
                
                if not version or not description:
                    logger.warning("Migration is missing version or description, skipping")
                    continue
                
                up_sql = migration_data.get('up_sql', [])
                down_sql = migration_data.get('down_sql', [])
                
                # Create and register migration
                migration = Migration(
                    version=version,
                    description=description,
                    up_sql=up_sql,
                    down_sql=down_sql
                )
                
                self.register_migration(migration)
                
        except Exception as e:
            logger.error(f"Error loading migrations from JSON file: {e}")
    
    def get_applied_migrations(self) -> List[str]:
        """
        Get a list of applied migration versions.
        
        Returns:
            List of applied migration versions
        """
        conn = None
        try:
            conn = get_db_connection(self.db_path)
            cursor = conn.execute(f"""
                SELECT version FROM {self.MIGRATIONS_TABLE}
                WHERE success = 1
                ORDER BY version
            """)
            return [row['version'] for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error getting applied migrations: {e}")
            return []
        finally:
            if conn:
                conn.close()
    
    def get_pending_migrations(self) -> List[str]:
        """
        Get a list of pending migration versions.
        
        Returns:
            List of pending migration versions
        """
        applied_versions = set(self.get_applied_migrations())
        all_versions = set(self.migrations.keys())
        
        return sorted(list(all_versions - applied_versions))
    
    def migrate(self, target_version: str = None) -> bool:
        """
        Migrate the database to the target version.
        
        Args:
            target_version: Target version (default: latest)
            
        Returns:
            True if successful, False otherwise
        """
        conn = None
        try:
            # Get applied migrations
            applied_versions = self.get_applied_migrations()
            
            # Get all versions
            all_versions = sorted(self.migrations.keys())
            
            # Determine target version
            if target_version is None:
                if not all_versions:
                    logger.info("No migrations to apply")
                    return True
                target_version = all_versions[-1]
            
            # Check if target version exists
            if target_version not in self.migrations:
                logger.error(f"Target version {target_version} does not exist")
                return False
            
            # Determine if upgrading or downgrading
            target_idx = all_versions.index(target_version)
            
            # Get the current version (the highest applied version)
            current_version = applied_versions[-1] if applied_versions else None
            current_idx = all_versions.index(current_version) if current_version in all_versions else -1
            
            # Create a backup before migration
            backup_path = f"{self.db_path}_backup_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
            if not backup_database(self.db_path, backup_path):
                logger.warning("Failed to create database backup before migration")
            
            # Perform migration
            conn = get_db_connection(self.db_path)
            
            if target_idx > current_idx:
                # Upgrading
                for version in all_versions[current_idx+1:target_idx+1]:
                    migration = self.migrations[version]
                    start_time = datetime.datetime.now()
                    
                    success = migration.upgrade(conn)
                    
                    if success:
                        # Record successful migration
                        execution_time = (datetime.datetime.now() - start_time).total_seconds()
                        self._record_migration(conn, migration, execution_time, True)
                        conn.commit()
                    else:
                        # Migration failed
                        conn.rollback()
                        logger.error(f"Migration to version {version} failed")
                        return False
            else:
                # Downgrading
                for version in reversed(all_versions[target_idx+1:current_idx+1]):
                    migration = self.migrations[version]
                    
                    success = migration.downgrade(conn)
                    
                    if success:
                        # Remove migration record
                        self._remove_migration_record(conn, version)
                        conn.commit()
                    else:
                        # Migration failed
                        conn.rollback()
                        logger.error(f"Downgrade from version {version} failed")
                        return False
            
            logger.info(f"Successfully migrated to version {target_version}")
            return True
            
        except Exception as e:
            logger.error(f"Error during migration: {e}")
            if conn:
                conn.rollback()
            return False
        finally:
            if conn:
                conn.close()
    
    def _record_migration(
        self, 
        conn: sqlite3.Connection, 
        migration: Migration, 
        execution_time: float,
        success: bool
    ) -> None:
        """
        Record a migration in the migrations table.
        
        Args:
            conn: Database connection
            migration: Applied migration
            execution_time: Migration execution time in seconds
            success: Whether the migration was successful
        """
        conn.execute(f"""
            INSERT INTO {self.MIGRATIONS_TABLE}
            (version, description, applied_at, execution_time, success)
            VALUES (?, ?, ?, ?, ?)
        """, (
            migration.version,
            migration.description,
            datetime.datetime.now().isoformat(),
            execution_time,
            1 if success else 0
        ))
    
    def _remove_migration_record(self, conn: sqlite3.Connection, version: str) -> None:
        """
        Remove a migration record from the migrations table.
        
        Args:
            conn: Database connection
            version: Migration version to remove
        """
        conn.execute(f"""
            DELETE FROM {self.MIGRATIONS_TABLE}
            WHERE version = ?
        """, (version,))
    
    def create_migration_file(self, description: str) -> str:
        """
        Create a new migration file.
        
        Args:
            description: Migration description
            
        Returns:
            Path to the created migration file
        """
        # Ensure migrations directory exists
        if not os.path.exists(self.migrations_dir):
            os.makedirs(self.migrations_dir)
        
        # Determine next version number
        all_versions = [int(v) for v in self.migrations.keys() if v.isdigit()]
        next_version = 1 if not all_versions else max(all_versions) + 1
        
        # Format version as 3-digit number
        version_str = f"{next_version:03d}"
        
        # Create migration filename
        slug = description.lower().replace(' ', '_')
        slug = re.sub(r'[^\w_]', '', slug)  # Remove non-alphanumeric characters
        
        filename = f"{version_str}_{slug}.py"
        file_path = os.path.join(self.migrations_dir, filename)
        
        # Create migration file
        with open(file_path, 'w') as f:
            f.write(f'''"""
Migration {version_str}: {description}
"""

# Migration description
description = "{description}"

# SQL statements for upgrading
up_sql = [
    """
    -- Add your SQL statements here
    """
]

# SQL statements for downgrading
down_sql = [
    """
    -- Add your SQL statements here
    """
]

# Optional Python function for complex upgrade logic
def up(conn):
    """
    Execute upgrade migration.
    
    Args:
        conn: Database connection
        
    Returns:
        True if successful, False otherwise
    """
    return True

# Optional Python function for complex downgrade logic
def down(conn):
    """
    Execute downgrade migration.
    
    Args:
        conn: Database connection
        
    Returns:
        True if successful, False otherwise
    """
    return True
''')
        
        logger.info(f"Created migration file: {file_path}")
        return file_path


def migrate_database(db_path: str, target_version: str = None) -> bool:
    """
    Convenience function to migrate a database to the target version.
    
    Args:
        db_path: Path to the database file
        target_version: Target version (default: latest)
        
    Returns:
        True if successful, False otherwise
    """
    manager = MigrationManager(db_path)
    manager.load_migrations_from_directory()
    return manager.migrate(target_version)


def create_migration(db_path: str, description: str) -> str:
    """
    Convenience function to create a new migration file.
    
    Args:
        db_path: Path to the database file
        description: Migration description
        
    Returns:
        Path to the created migration file
    """
    manager = MigrationManager(db_path)
    return manager.create_migration_file(description)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Database Migration Utility")
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # Migrate command
    migrate_parser = subparsers.add_parser("migrate", help="Migrate database to target version")
    migrate_parser.add_argument("--db", required=True, help="Path to database file")
    migrate_parser.add_argument("--version", help="Target version (default: latest)")
    
    # Create migration command
    create_parser = subparsers.add_parser("create", help="Create a new migration file")
    create_parser.add_argument("--db", required=True, help="Path to database file")
    create_parser.add_argument("--description", required=True, help="Migration description")
    
    # Show migrations command
    status_parser = subparsers.add_parser("status", help="Show migration status")
    status_parser.add_argument("--db", required=True, help="Path to database file")
    
    args = parser.parse_args()
    
    if args.command == "migrate":
        if migrate_database(args.db, args.version):
            print("Migration successful!")
        else:
            print("Migration failed!")
            
    elif args.command == "create":
        file_path = create_migration(args.db, args.description)
        print(f"Created migration file: {file_path}")
        
    elif args.command == "status":
        manager = MigrationManager(args.db)
        manager.load_migrations_from_directory()
        
        applied = manager.get_applied_migrations()
        pending = manager.get_pending_migrations()
        
        print("Migration Status:")
        print(f"- Applied migrations: {len(applied)}")
        for version in applied:
            migration = manager.migrations.get(version)
            description = migration.description if migration else "Unknown"
            print(f"  - {version}: {description}")
        
        print(f"- Pending migrations: {len(pending)}")
        for version in pending:
            migration = manager.migrations.get(version)
            description = migration.description if migration else "Unknown"
            print(f"  - {version}: {description}")
    else:
        parser.print_help()
```
---

Now let's complete the `config_utils.py` implementation by adding validation capabilities:

{{@CAPTURE_ARTIFACT_CONTENT:undefined}}

Module Summaries and Integration Guide
--------------------------------------

I've now completed the two partially implemented modules:

### 1\. `database_migrations.py`

The completed database migration utility provides:

*   A `Migration` class to define individual schema migrations
*   A `MigrationManager` for tracking and executing migrations
*   Support for both SQL-based and Python function-based migrations
*   Version tracking in a database table
*   Ability to migrate both up and down to specific versions
*   Command-line interface for common migration tasks
*   Automatic database backups before migrations
*   Migration file creation with templates
*   Migration status reporting

This module allows database administrators to safely evolve the database schema over time with proper versioning and rollback capabilities.

### 2\. `config_utils.py`

The completed configuration utility provides:

*   Centralized configuration management
*   Environment-specific configuration
*   Configuration validation with detailed schemas
*   Support for different data types (strings, numbers, booleans, lists, objects)
*   Default configurations for all project components
*   Environment variable integration
*   Command-line interface for common configuration tasks
*   Dot notation for accessing nested configuration values
*   Configuration merging capabilities

This module ensures consistent, validated configuration across the entire application, with proper error handling and type conversions.

Integration Guide
-----------------

To integrate these modules with the existing codebase:

### For database migrations:

1.  Create a `migrations` directory in your project root
2.  Generate migration files for schema changes:
    ```
    python database_migrations.py create --db CHATGPT_files.db --description "Create users table"
    ```
3.  Edit the generated migration file to add your SQL or Python code
4.  Run the migration:
    ```
    python database_migrations.py migrate --db CHATGPT_files.db
    ```
5.  In your application code, replace direct schema modifications with migrations

### For configuration:

1.  Generate a default configuration file:
    ```
    python config_utils.py generate --output config.json
    ```
2.  Edit the configuration file to match your environment
3.  In your application code, replace hardcoded configuration with:
    ```python
    from config_utils import get_config
    
    config = get_config()
    db_path = config.get('database.files_db')
    ```
4.  Validate your configuration during startup:
    ```python
    from config_utils import validate_config
    
    is_valid, errors = validate_config()
    if not is_valid:
        # Handle invalid configuration
    ```

These modules will significantly improve the maintainability, flexibility, and robustness of the ChatGPT Data Processor project.

## User
**Prompt to Claude for Comprehensive Work Archiving:** **"Context Limit Reached: Comprehensive Archival Request"** Claude, we've reached the limit of the current context window, but I need to preserve **all aspects** of our current work. Please perform the following tasks meticulously: 1. **Detailed Recap**: \* Summarize the entire process we have followed so far, step-by-step ("blow-by-blow") from initial objective through each key decision point and conclusion we've made. 2. ****Artifacts and Deliverables****: \* List clearly each artifact, document, piece of code, summary, and other deliverables produced. \* For each artifact, provide a concise but descriptive explanation of its purpose, current state, and where applicable, next steps. 3. ****Reference Section****: \* Include clear cross-references between artifacts and discussions to ensure coherence. \* Clearly identify filenames, or if necessary, suggest intuitive naming conventions. 4. ****Outstanding Tasks and Next Steps****: \* Clearly outline immediate and future tasks, decisions that still need to be made, or potential improvements. 5. **Detailed Work Log**: \* Provide a chronological "blow-by-blow" recap highlighting each significant interaction, decision, iteration, and pivot we made together. ****Format Requirements****: \* Structure your response clearly, with numbered sections as above, suitable for direct future referencing or importing into other tools or AI assistants. \* If possible, clearly mark code snippets or structured data with easily parsable markers (e.g., Markdown fenced blocks, YAML front matter, or JSON blocks). **Next Steps**: Upon completion of this archival snapshot, I will reset the context window. Afterward, I'll provide this snapshot back to you so we can resume exactly from where we paused.

## Claude
Meticulously architected comprehensive project documentation and roadmap.

5s

I need to create a comprehensive archival document that captures all aspects of our work so far. Let me organize this according to the requested format with five main sections:

1.  Detailed Recap
2.  Artifacts and Deliverables
3.  Reference Section
4.  Outstanding Tasks and Next Steps
5.  Detailed Work Log

Let me think through each section carefully:

### 1\. Detailed Recap

I'll provide a chronological summary of what we've done from the beginning:

*   Initial assessment of the ChatGPT Data Processor project from the repomix file
*   Identification of key areas for improvement
*   Decision to create utility modules to address identified issues
*   Implementation of database\_utils.py and logging\_utils.py for foundational improvements
*   Implementation of security\_utils.py and pattern\_detector.py for specialized functionality
*   Starting work on database\_migrations.py and config\_utils.py (partial implementations)
*   Completion of database\_migrations.py with full migration capabilities
*   Completion of config\_utils.py with validation features

### 2\. Artifacts and Deliverables

For each module we've created or completed:

*   database\_utils.py
*   logging\_utils.py
*   security\_utils.py
*   pattern\_detector.py
*   database\_migrations.py
*   config\_utils.py

I'll describe each one's purpose, current state, and next steps.

### 3\. Reference Section

I'll create cross-references between artifacts and include the proper filenames.

### 4\. Outstanding Tasks and Next Steps

I'll outline what remains to be done:

*   Integration of the utilities with the existing codebase
*   Unit testing
*   Documentation
*   Enhanced features planned in the roadmap
*   Web interface improvements
*   Any remaining partial implementations

### 5\. Detailed Work Log

I'll create a chronological log of our interactions and decisions.

Now, let me create this comprehensive document.

Context Limit Reached: Comprehensive Archival Snapshot
======================================================

1\. Detailed Recap
------------------

Our work has focused on improving the ChatGPT Data Processor project, a suite of tools designed to analyze and visualize ChatGPT conversation data with specific features for neurodivergent users. The process followed these steps:

1.  **Initial Assessment**: We began by analyzing the complete codebase provided in a repomix file, identifying the project's structure, components, and opportunities for improvement.
2.  **Improvement Planning**: We identified several critical areas needing enhancement:
    *   Inconsistent error handling
    *   Extensive code duplication (especially in database operations)
    *   Lack of proper database schema evolution
    *   Security vulnerabilities in web interfaces
    *   Limited pattern detection for neurodivergent-specific metrics
    *   Scattered configuration management
3.  **Utility Module Development**: We designed and implemented several utility modules to address these issues:
    *   `database_utils.py` for centralized database access
    *   `logging_utils.py` for standardized logging
    *   `security_utils.py` for input validation and protection
    *   `pattern_detector.py` for enhanced neurodivergent pattern detection
4.  **Partial Implementation Completion**: In our latest work, we completed two partially implemented modules:
    *   `database_migrations.py` for schema versioning and migrations
    *   `config_utils.py` for centralized configuration with validation
5.  **Integration Planning**: We created guidelines for integrating these modules with the existing codebase.

2\. Artifacts and Deliverables
------------------------------

1.  **database\_utils.py**
    *   **Purpose**: Provides centralized database access with connection pooling, standardized queries, and error handling
    *   **Current State**: Complete implementation with connection management, parameterized queries, and transaction support
    *   **Next Steps**: Integration with existing database operations in the codebase
2.  **logging\_utils.py**
    *   **Purpose**: Centralizes logging with neurodivergent-friendly error formatting
    *   **Current State**: Complete implementation with standardized patterns and accessible error messages
    *   **Next Steps**: Replace scattered logging implementations throughout the codebase
3.  **security\_utils.py**
    *   **Purpose**: Provides input validation, sanitization, and security protections
    *   **Current State**: Complete implementation with HTML sanitization, SQL injection protection, CSRF protection
    *   **Next Steps**: Integrate with web interfaces to secure user inputs
4.  **pattern\_detector.py**
    *   **Purpose**: Enhances neurodivergent-specific pattern detection capabilities
    *   **Current State**: Comprehensive implementation for detecting hyperfocus, executive function, emotional regulation, social interaction challenges, and more
    *   **Next Steps**: Integrate with NLP pipeline to replace basic pattern detection
5.  **database\_migrations.py** (Newly Completed)
    *   **Purpose**: Manages database schema evolution with versioning
    *   **Current State**: Complete implementation with Migration and MigrationManager classes, supporting both SQL and Python-based migrations
    *   **Next Steps**: Create migration files for existing schema and implement in the database initialization process
6.  **config\_utils.py** (Newly Completed)
    *   **Purpose**: Centralizes configuration management with validation
    *   **Current State**: Complete implementation with environment-specific configuration, schema validation, and CLI tools
    *   **Next Steps**: Replace hardcoded configurations throughout the codebase

3\. Reference Section
---------------------

### Module Dependencies

*   **database\_migrations.py** → depends on → **database\_utils.py** for database connections
*   **All modules** → depend on → **logging\_utils.py** for standardized logging
*   **pattern\_detector.py** → will enhance → **core/nlp\_pipeline.py** and **core/metadata\_extractor.py**
*   **security\_utils.py** → will secure → **chatgpt\_dashboard.py** and **simple\_chatgpt\_explorer.py**
*   **config\_utils.py** → will configure → all application components

### Integration Points

1.  **Database Operations**:
    *   Replace direct `sqlite3` connections in `chatgpt_processor.py`, `chatgpt_dashboard.py`, etc.
    *   Example:
        ```python
        # Before
        conn = sqlite3.connect('CHATGPT_files.db')
        
        # After
        from database_utils import get_db_connection
        conn = get_db_connection('CHATGPT_files.db')
        ```
2.  **Configuration Usage**:
    *   Replace hardcoded values with configuration:
        ```python
        # Before
        db_path = 'CHATGPT_files.db'
        
        # After
        from config_utils import get_config
        config = get_config()
        db_path = config.get('database.files_db')
        ```
3.  **Input Validation**:
    *   Add validation to web interfaces:
        ```python
        # Before
        search_term = request.args.get('q', '')
        
        # After
        from security_utils import sanitize_html, validate_query_param
        search_term_raw = request.args.get('q', '')
        is_valid, error = validate_query_param(search_term_raw, str)
        if is_valid:
            search_term = sanitize_html(search_term_raw)
        else:
            return jsonify({'error': error}), 400
        ```

4\. Outstanding Tasks and Next Steps
------------------------------------

### Immediate Tasks

1.  **Integration of Utility Modules**:
    *   Create integration plan for each utility module
    *   Modify existing files to use the new utilities
    *   Ensure backward compatibility during transition
2.  **Testing Framework Development**:
    *   Create unit tests for each utility module
    *   Develop integration tests for the full application
    *   Implement test automation
3.  **Database Migration Implementation**:
    *   Create migration files for the current schema
    *   Implement migration process in application startup

### Medium-Term Tasks

1.  **Enhanced Neurodivergent Features**:
    *   Improve pattern detection with more sophisticated algorithms
    *   Implement visualizations for detected patterns
    *   Add customizable sensitivity settings for different users
2.  **Web Interface Security Hardening**:
    *   Implement CSRF protection in all forms
    *   Add input validation to all user inputs
    *   Create secure authentication if needed
3.  **Documentation Development**:
    *   Create API documentation for utility modules
    *   Write user guides for neurodivergent features
    *   Document database schema and migrations

### Future Enhancements

1.  **Multi-Sensory Data Experience**:
    *   Implement data sonification for pattern exploration
    *   Develop visual-spatial representations of conversation data
    *   Create haptic feedback options
2.  **Advanced Pattern Recognition**:
    *   Implement machine learning for pattern detection
    *   Add support for personalized pattern identification
    *   Develop pattern comparison across conversations
3.  **Personal Knowledge Twin Integration**:
    *   Explore integration with personal knowledge systems
    *   Implement knowledge extraction for long-term insights
    *   Develop knowledge sharing capabilities

5\. Detailed Work Log
---------------------

1.  **Initial Assessment** (Beginning of the Project):
    *   Analyzed the repomix file containing the complete codebase
    *   Identified key components: database operations, processing scripts, web interfaces
    *   Noted technical debt: code duplication, inconsistent error handling, security issues
2.  **Improvement Planning**:
    *   Identified critical areas for improvement
    *   Decided on a modular approach with utility classes
    *   Prioritized foundational components (database, logging)
3.  **Utility Development - Phase 1**:
    *   Created `database_utils.py` with connection pooling
    *   Implemented standardized query execution
    *   Added transaction support and error handling
4.  **Utility Development - Phase 2**:
    *   Developed `logging_utils.py` for centralized logging
    *   Added neurodivergent-friendly error messaging
    *   Implemented standardized logging patterns
5.  **Utility Development - Phase 3**:
    *   Implemented `security_utils.py` with input validation
    *   Added sanitization functions for HTML and SQL
    *   Created parameter validation for web APIs
6.  **Pattern Detection Enhancement**:
    *   Developed comprehensive `pattern_detector.py`
    *   Implemented detection for various neurodivergent patterns
    *   Created analysis and scoring algorithms
7.  **First Context Transfer**:
    *   Created a comprehensive package of utilities
    *   Transferred work to a new context window
    *   Reviewed progress and identified partial implementations
8.  **Completion Work**:
    *   Completed `database_migrations.py` with full migration capabilities
    *   Added support for both SQL and Python-based migrations
    *   Implemented version tracking and CLI tools
9.  **Final Utility Completion**:
    *   Completed `config_utils.py` with validation capabilities
    *   Added support for environment-specific configuration
    *   Implemented schema validation and CLI tools
10.  **Integration Planning**:
    *   Created guidelines for integrating utilities with existing code
    *   Developed example code for different integration scenarios
    *   Outlined testing and validation approaches

Throughout this process, we maintained a focus on modularity, code reuse, standardization, and neurodivergent-friendly features. Each utility was designed to work independently while also integrating smoothly with the existing codebase.

## User
What's next?

## Claude
Mapped out utility module integration strategy for project.

3s

Based on the comprehensive archival snapshot, I should suggest the next logical steps in the project. Looking at what we've completed and what's outlined in the "Outstanding Tasks and Next Steps" section, the most immediate priority seems to be integrating the utility modules with the existing codebase.

Since we've completed all the utility modules:

1.  database\_utils.py
2.  logging\_utils.py
3.  security\_utils.py
4.  pattern\_detector.py
5.  database\_migrations.py
6.  config\_utils.py

The next step should be to start integrating these with the existing codebase components. This is listed as an immediate task in the archival snapshot.

I should offer some specific suggestions about which files to start with, the integration approach (e.g., gradual vs. all at once), and how to ensure backwards compatibility during the transition.

Now that we've completed all the utility modules, our next logical step is to integrate them with the existing codebase. I recommend the following approach:

Integration Plan
----------------

### 1\. Create an Integration Strategy

We should start with the most foundational utilities and work our way up:

1.  First integrate `logging_utils.py` since other modules depend on it
2.  Then integrate `database_utils.py` to standardize all database operations
3.  Next implement `config_utils.py` to centralize configuration
4.  Implement `database_migrations.py` for schema management
5.  Add `security_utils.py` to web interfaces
6.  Finally enhance the NLP pipeline with `pattern_detector.py`

### 2\. Begin with a Pilot Integration

Let's start by integrating with a single component as a proof of concept. The `simple_chatgpt_explorer.py` file would be a good candidate since:

*   It's relatively self-contained
*   It uses database operations extensively
*   It has a web interface that would benefit from security improvements

### 3\. Testing Framework

Before widespread integration, we should establish:

*   Unit tests for each utility
*   Integration tests for modified components
*   Regression tests to ensure existing functionality isn't broken

### 4\. Documentation

As we integrate, we should document:

*   Integration patterns for other developers
*   Changes to component interfaces
*   New configuration options

Would you like me to:

1.  Start with integrating these utilities into `simple_chatgpt_explorer.py` as a pilot?
2.  Create a testing framework first?
3.  Focus on database migrations to properly version the database schema?
4.  Work on something else?

