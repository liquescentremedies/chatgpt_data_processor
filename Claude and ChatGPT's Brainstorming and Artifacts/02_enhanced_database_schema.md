# Enhanced Database Schema for ChatGPT Data Processor

This file contains the code for the enhanced database schema, extracted from the brainstorming files. The schema is designed specifically for neurodivergent-focused analysis.

## DatabaseSchema Class

```python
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
            
            # Check current schema version
            try:
                cursor.execute("SELECT value FROM metadata WHERE key = 'schema_version'")
                result = cursor.fetchone()
                current_version = result[0] if result else "0.0"
            except sqlite3.OperationalError:
                # Metadata table doesn't exist yet
                current_version = "0.0"
            
            self.logger.info(f"Current schema version: {current_version}")
            
            # Perform upgrades based on current version
            if current_version == "0.0":
                # Original schema - upgrade to 1.0
                self._upgrade_from_original(cursor)
                cursor.execute("CREATE TABLE IF NOT EXISTS metadata (id INTEGER PRIMARY KEY, key TEXT, value TEXT)")
                cursor.execute("INSERT INTO metadata (key, value) VALUES (?, ?)", ("schema_version", "1.0"))
            
            # Add more upgrade paths here as needed
            # elif current_version == "1.0":
            #     self._upgrade_from_1_0_to_1_1(cursor)
            
            conn.commit()
            conn.close()
            
            self.logger.info("Database schema upgraded successfully")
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
            key TEXT NOT NULL,
            value TEXT,
            UNIQUE(key)
        )
        ''')
    
    def _create_conversations_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the conversations table with enhanced fields."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversations (
            id TEXT PRIMARY KEY,
            title TEXT,
            create_time TEXT,
            update_time TEXT,
            model TEXT,
            model_version TEXT,
            full_text TEXT,
            summary TEXT,
            word_count INTEGER,
            message_count INTEGER,
            user_message_count INTEGER,
            assistant_message_count INTEGER,
            average_user_message_length REAL,
            average_assistant_message_length REAL,
            complexity_score REAL,
            focus_score REAL,
            emotional_valence REAL,
            emotional_arousal REAL,
            task_oriented INTEGER,
            contains_code INTEGER,
            contains_lists INTEGER,
            contains_questions INTEGER,
            embedding_json TEXT,
            cluster_id INTEGER
        )
        ''')
    
    def _create_messages_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the messages table with enhanced fields."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY,
            conversation_id TEXT,
            message_id TEXT,
            role TEXT,
            create_time TEXT,
            text TEXT,
            word_count INTEGER,
            complexity_score REAL,
            sentiment_score REAL,
            contains_question INTEGER,
            contains_code INTEGER,
            contains_list INTEGER,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
        )
        ''')
    
    def _create_topics_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the topics table."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS topics (
            id INTEGER PRIMARY KEY,
            name TEXT UNIQUE,
            category TEXT,
            is_special_interest INTEGER DEFAULT 0,
            interest_level INTEGER DEFAULT 0,
            first_seen TEXT,
            last_seen TEXT,
            occurrence_count INTEGER DEFAULT 0
        )
        ''')
    
    def _create_conversation_topics_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the conversation_topics junction table."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversation_topics (
            id INTEGER PRIMARY KEY,
            conversation_id TEXT,
            topic_id INTEGER,
            relevance REAL,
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
            conversation_id TEXT,
            timestamp TEXT,
            valence REAL,  -- positive vs negative (-1 to 1)
            arousal REAL,  -- intensity (0 to 1)
            dominant_emotion TEXT,
            emotional_stability REAL,  -- consistency (0 to 1)
            emotional_triggers TEXT,
            notes TEXT,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
        )
        ''')
    
    def _create_cognitive_patterns_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the cognitive patterns table."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS cognitive_patterns (
            id INTEGER PRIMARY KEY,
            conversation_id TEXT,
            timestamp TEXT,
            focus_level REAL,  -- 0 to 1
            complexity_level REAL,  -- 0 to 1
            abstraction_level REAL,  -- concrete to abstract (0 to 1)
            cognitive_style TEXT,  -- visual, verbal, etc.
            context_switching INTEGER,  -- count of topic changes
            hyperfocus_detected INTEGER,
            notes TEXT,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
        )
        ''')
    
    def _create_executive_function_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the executive function metrics table."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS executive_function (
            id INTEGER PRIMARY KEY,
            conversation_id TEXT,
            timestamp TEXT,
            planning_evident INTEGER,
            organization_level REAL,  -- 0 to 1
            task_initiation_count INTEGER,
            task_completion_count INTEGER,
            time_management_references INTEGER,
            prioritization_evident INTEGER,
            working_memory_challenges INTEGER,
            notes TEXT,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
        )
        ''')
    
    def _create_tasks_table(self, cursor: sqlite3.Cursor) -> None:
        """Create the tasks table for tracking tasks mentioned in conversations."""
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY,
            conversation_id TEXT,
            message_id TEXT,
            description TEXT,
            created_time TEXT,
            due_date TEXT,
            priority TEXT,
            status TEXT,
            completed INTEGER DEFAULT 0,
            completed_time TEXT,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
        )
        ''')
    
    def _create_indices(self, cursor: sqlite3.Cursor) -> None:
        """Create indices for better query performance."""
        # Conversations indices
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversations_create_time ON conversations(create_time)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversations_model ON conversations(model)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversations_complexity ON conversations(complexity_score)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversations_focus ON conversations(focus_score)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conversations_cluster ON conversations(cluster_id)")
        
        # Messages indices
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_messages_role ON messages(role)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_messages_create_time ON messages(create_time)")
        
        # Topics indices
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_topics_name ON topics(name)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_topics_interest ON topics(is_special_interest)")
        
        # Conversation topics indices
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conv_topics_conversation ON conversation_topics(conversation_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conv_topics_topic ON conversation_topics(topic_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_conv_topics_relevance ON conversation_topics(relevance)")
    
    def _create_fts_tables(self, cursor: sqlite3.Cursor) -> None:
        """Create FTS (Full-Text Search) virtual tables."""
        # Check if the SQLite version supports FTS5
        try:
            cursor.execute("SELECT sqlite_version()")
            version = cursor.fetchone()[0]
            major_version = int(version.split('.')[0])
            
            if major_version >= 3:
                # Create FTS5 virtual table for conversations
                cursor.execute('''
                CREATE VIRTUAL TABLE IF NOT EXISTS conversations_fts USING fts5(
                    title, 
                    full_text,
                    summary,
                    content='conversations',
                    content_rowid='rowid'
                )
                ''')
                
                # Create FTS5 virtual table for messages
                cursor.execute('''
                CREATE VIRTUAL TABLE IF NOT EXISTS messages_fts USING fts5(
                    text,
                    content='messages',
                    content_rowid='rowid'
                )
                ''')
                
                # Create triggers to keep FTS tables in sync with main tables
                self._create_fts_triggers(cursor)
            else:
                self.logger.warning(f"SQLite version {version} may not fully support FTS5. Some search features may be limited.")
        except Exception as e:
            self.logger.warning(f"Error creating FTS tables: {e}")
    
    def _create_fts_triggers(self, cursor: sqlite3.Cursor) -> None:
        """Create triggers to keep FTS tables in sync with main tables."""
        # Conversations FTS triggers
        cursor.execute('''
        CREATE TRIGGER IF NOT EXISTS conversations_ai AFTER INSERT ON conversations BEGIN
            INSERT INTO conversations_fts(rowid, title, full_text, summary) 
            VALUES (new.rowid, new.title, new.full_text, new.summary);
        END
        ''')
        
        cursor.execute('''
        CREATE TRIGGER IF NOT EXISTS conversations_ad AFTER DELETE ON conversations BEGIN
            INSERT INTO conversations_fts(conversations_fts, rowid, title, full_text, summary) 
            VALUES('delete', old.rowid, old.title, old.full_text, old.summary);
        END
        ''')
        
        cursor.execute('''
        CREATE TRIGGER IF NOT EXISTS conversations_au AFTER UPDATE ON conversations BEGIN
            INSERT INTO conversations_fts(conversations_fts, rowid, title, full_text, summary) 
            VALUES('delete', old.rowid, old.title, old.full_text, old.summary);
            INSERT INTO conversations_fts(rowid, title, full_text, summary) 
            VALUES (new.rowid, new.title, new.full_text, new.summary);
        END
        ''')
        
        # Messages FTS triggers
        cursor.execute('''
        CREATE TRIGGER IF NOT EXISTS messages_ai AFTER INSERT ON messages BEGIN
            INSERT INTO messages_fts(rowid, text) VALUES (new.rowid, new.text);
        END
        ''')
        
        cursor.execute('''
        CREATE TRIGGER IF NOT EXISTS messages_ad AFTER DELETE ON messages BEGIN
            INSERT INTO messages_fts(messages_fts, rowid, text) VALUES('delete', old.rowid, old.text);
        END
        ''')
        
        cursor.execute('''
        CREATE TRIGGER IF NOT EXISTS messages_au AFTER UPDATE ON messages BEGIN
            INSERT INTO messages_fts(messages_fts, rowid, text) VALUES('delete', old.rowid, old.text);
            INSERT INTO messages_fts(rowid, text) VALUES (new.rowid, new.text);
        END
        ''')
    
    def _upgrade_from_original(self, cursor: sqlite3.Cursor) -> None:
        """
        Upgrade from the original schema to version 1.0.
        
        Handles migrating data from old table structures if they exist.
        """
        # Check if original tables exist
        try:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='conversations'")
            has_conversations = cursor.fetchone() is not None
            
            if has_conversations:
                # Back up original tables
                cursor.execute("ALTER TABLE conversations RENAME TO conversations_old")
                cursor.execute("ALTER TABLE messages RENAME TO messages_old")
                
                # Create new tables
                self._create_conversations_table(cursor)
                self._create_messages_table(cursor)
                self._create_topics_table(cursor)
                self._create_conversation_topics_table(cursor)
                self._create_emotional_patterns_table(cursor)
                self._create_cognitive_patterns_table(cursor)
                self._create_executive_function_table(cursor)
                self._create_tasks_table(cursor)
                
                # Migrate data
                cursor.execute('''
                INSERT INTO conversations (id, title, create_time, update_time, model, full_text)
                SELECT id, title, create_time, update_time, model, full_text FROM conversations_old
                ''')
                
                cursor.execute('''
                INSERT INTO messages (conversation_id, message_id, role, create_time, text)
                SELECT conversation_id, message_id, role, create_time, text FROM messages_old
                ''')
                
                self.logger.info("Migrated data from original schema to version 1.0")
            else:
                # Create new tables from scratch
                self._create_conversations_table(cursor)
                self._create_messages_table(cursor)
                self._create_topics_table(cursor)
                self._create_conversation_topics_table(cursor)
                self._create_emotional_patterns_table(cursor)
                self._create_cognitive_patterns_table(cursor)
                self._create_executive_function_table(cursor)
                self._create_tasks_table(cursor)
                
                self.logger.info("Created new tables for schema version 1.0")
            
            # Create indices and FTS tables
            self._create_indices(cursor)
            self._create_fts_tables(cursor)
            
        except Exception as e:
            self.logger.error(f"Error during schema upgrade: {e}")
            raise
```

## Helper Functions for Database Operations

```python
def create_database(db_path: str) -> bool:
    """
    Create a new enhanced database.
    
    Args:
        db_path: Path to the database file
        
    Returns:
        True if successful, False otherwise
    """
    schema = DatabaseSchema(db_path)
    return schema.init_database()

def store_conversation(db_path: str, conversation: Dict[str, Any], analysis_results: Optional[Dict[str, Any]] = None) -> bool:
    """
    Store a conversation and optional analysis results in the database.
    
    Args:
        db_path: Path to the database file
        conversation: Parsed conversation data
        analysis_results: Optional analysis results from NLP pipeline
        
    Returns:
        True if successful, False otherwise
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Extract basic conversation data
        conv_id = conversation.get('id', 'unknown')
        title = conversation.get('title', 'Untitled')
        create_time = conversation.get('create_time', '')
        update_time = conversation.get('update_time', '')
        model = conversation.get('model', '')
        model_version = conversation.get('model_version', '')
        
        # Extract full text
        full_text = conversation.get('full_text', '')
        if not full_text and 'messages' in conversation:
            full_text = ' '.join([msg.get('text', '') for msg in conversation['messages']])
        
        # Calculate basic metrics
        messages = conversation.get('messages', [])
        message_count = len(messages)
        user_messages = [msg for msg in messages if msg.get('role') == 'user']
        assistant_messages = [msg for msg in messages if msg.get('role') == 'assistant']
        user_message_count = len(user_messages)
        assistant_message_count = len(assistant_messages)
        
        # Calculate average message lengths
        user_lengths = [len(msg.get('text', '')) for msg in user_messages]
        assistant_lengths = [len(msg.get('text', '')) for msg in assistant_messages]
        avg_user_length = sum(user_lengths) / len(user_lengths) if user_lengths else 0
        avg_assistant_length = sum(assistant_lengths) / len(assistant_lengths) if assistant_lengths else 0
        
        # Word count
        word_count = len(full_text.split())
        
        # Additional metrics from analysis results
        summary = ''
        complexity_score = 0.0
        focus_score = 0.0
        emotional_valence = 0.0
        emotional_arousal = 0.0
        task_oriented = 0
        contains_code = 0
        contains_lists = 0
        contains_questions = 0
        embedding_json = None
        cluster_id = None
        
        if analysis_results:
            summary = analysis_results.get('summary', '')
            complexity_score = analysis_results.get('complexity_score', 0.0)
            focus_score = analysis_results.get('focus_score', 0.0)
            
            sentiment = analysis_results.get('sentiment', {})
            emotional_valence = sentiment.get('valence', 0.0)
            emotional_arousal = sentiment.get('arousal', 0.0)
            
            # Extract patterns
            patterns = analysis_results.get('cognitive_patterns', [])
            task_oriented = 1 if any(p.get('type') == 'task_oriented' for p in patterns) else 0
            contains_code = 1 if any(p.get('type') == 'contains_code' for p in patterns) else 0
            contains_lists = 1 if any(p.get('type') == 'contains_lists' for p in patterns) else 0
            contains_questions = 1 if any(p.get('type') == 'contains_questions' for p in patterns) else 0
            
            # Embedding and cluster
            if 'embedding' in analysis_results and analysis_results['embedding']:
                embedding_json = json.dumps(analysis_results['embedding'])
            
            cluster_id = analysis_results.get('cluster')
        
        # Store conversation
        cursor.execute('''
        INSERT OR REPLACE INTO conversations (
            id, title, create_time, update_time, model, model_version, full_text, 
            summary, word_count, message_count, user_message_count, assistant_message_count,
            average_user_message_length, average_assistant_message_length, complexity_score,
            focus_score, emotional_valence, emotional_arousal, task_oriented, contains_code,
            contains_lists, contains_questions, embedding_json, cluster_id
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            conv_id, title, create_time, update_time, model, model_version, full_text,
            summary, word_count, message_count, user_message_count, assistant_message_count,
            avg_user_length, avg_assistant_length, complexity_score, focus_score,
            emotional_valence, emotional_arousal, task_oriented, contains_code,
            contains_lists, contains_questions, embedding_json, cluster_id
        ))
        
        # Store messages
        for msg in messages:
            msg_id = msg.get('id', '')
            role = msg.get('role', '')
            msg_create_time = msg.get('create_time', '')
            text = msg.get('text', '')
            
            # Calculate message metrics
            msg_word_count = len(text.split())
            msg_complexity = 0.0
            msg_sentiment = 0.0
            msg_contains_question = 1 if '?' in text else 0
            msg_contains_code = 1 if '```' in text else 0
            msg_contains_list = 1 if any(line.strip().startswith(('-', '*', '1.')) for line in text.split('\n')) else 0
            
            cursor.execute('''
            INSERT OR REPLACE INTO messages (
                conversation_id, message_id, role, create_time, text, word_count,
                complexity_score, sentiment_score, contains_question, contains_code, contains_list
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                conv_id, msg_id, role, msg_create_time, text, msg_word_count,
                msg_complexity, msg_sentiment, msg_contains_question, msg_contains_code, msg_contains_list
            ))
        
        # Store topics if available in analysis results
        if analysis_results and 'topics' in analysis_results:
            for topic in analysis_results['topics']:
                topic_name = topic.get('name', '')
                if not topic_name:
                    continue
                
                # Check if topic exists
                cursor.execute("SELECT id FROM topics WHERE name = ?", (topic_name,))
                result = cursor.fetchone()
                
                if result:
                    topic_id = result[0]
                    # Update topic
                    cursor.execute('''
                    UPDATE topics SET 
                        last_seen = ?,
                        occurrence_count = occurrence_count + 1
                    WHERE id = ?
                    ''', (create_time, topic_id))
                else:
                    # Create new topic
                    cursor.execute('''
                    INSERT INTO topics (name, category, first_seen, last_seen, occurrence_count)
                    VALUES (?, ?, ?, ?, ?)
                    ''', (topic_name, '', create_time, create_time, 1))
                    
                    cursor.execute("SELECT last_insert_rowid()")
                    topic_id = cursor.fetchone()[0]
                
                # Link topic to conversation
                relevance = topic.get('relevance', 0.0)
                cursor.execute('''
                INSERT OR REPLACE INTO conversation_topics (conversation_id, topic_id, relevance)
                VALUES (?, ?, ?)
                ''', (conv_id, topic_id, relevance))
        
        # Store emotional patterns if available
        if analysis_results and 'sentiment' in analysis_results:
            sentiment = analysis_results['sentiment']
            cursor.execute('''
            INSERT INTO emotional_patterns (
                conversation_id, timestamp, valence, arousal, dominant_emotion, emotional_stability
            ) VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                conv_id, create_time, sentiment.get('valence', 0.0), sentiment.get('arousal', 0.0),
                sentiment.get('dominant_emotion', ''), sentiment.get('stability', 0.0)
            ))
        
        # Store cognitive patterns if available
        if analysis_results and 'cognitive_patterns' in analysis_results:
            patterns = analysis_results['cognitive_patterns']
            focus_level = 0.0
            complexity_level = 0.0
            abstraction_level = 0.0
            cognitive_style = ''
            context_switching = 0
            hyperfocus_detected = 0
            
            for pattern in patterns:
                pattern_type = pattern.get('type', '')
                if pattern_type == 'focus':
                    focus_level = pattern.get('value', 0.0)
                elif pattern_type == 'complexity':
                    complexity_level = pattern.get('value', 0.0)
                elif pattern_type == 'abstraction':
                    abstraction_level = pattern.get('value', 0.0)
                elif pattern_type == 'cognitive_style':
                    cognitive_style = pattern.get('value', '')
                elif pattern_type == 'context_switching':
                    context_switching = pattern.get('value', 0)
                elif pattern_type == 'hyperfocus':
                    hyperfocus_detected = 1 if pattern.get('value', False) else 0
            
            cursor.execute('''
            INSERT INTO cognitive_patterns (
                conversation_id, timestamp, focus_level, complexity_level, abstraction_level,
                cognitive_style, context_switching, hyperfocus_detected
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                conv_id, create_time, focus_level, complexity_level, abstraction_level,
                cognitive_style, context_switching, hyperfocus_detected
            ))
        
        # Store executive function metrics if available
        if analysis_results and 'exec_function_markers' in analysis_results:
            exec_function = analysis_results['exec_function_markers']
            cursor.execute('''
            INSERT INTO executive_function (
                conversation_id, timestamp, planning_evident, organization_level,
                task_initiation_count, task_completion_count, time_management_references,
                prioritization_evident, working_memory_challenges
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                conv_id, create_time, 
                1 if exec_function.get('planning_evident', False) else 0,
                exec_function.get('organization_level', 0.0),
                exec_function.get('task_initiation_count', 0),
                exec_function.get('task_completion_count', 0),
                exec_function.get('time_management_references', 0),
                1 if exec_function.get('prioritization_evident', False) else 0,
                exec_function.get('working_memory_challenges', 0)
            ))
        
        conn.commit()
        conn.close()
        return True
        
    except Exception as e:
        logging.error(f"Error storing conversation in database: {e}")
        if conn:
            conn.rollback()
            conn.close()
        return False
```
