# Enhanced JSON Parser for ChatGPT Data

This file contains the code for the enhanced JSON parser, extracted from the brainstorming files. The parser is designed to extract and process ChatGPT conversation data with a focus on neurodivergent-relevant features.

## ChatGPTJSONParser Class

```python
#!/usr/bin/env python3
"""
Enhanced JSON Parser for ChatGPT Data Processor

This module provides functionality for parsing ChatGPT conversation JSON data
with enhanced metadata extraction focused on neurodivergent-relevant features.
"""

import json
import logging
import re
import os
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime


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
    
    def parse_file(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a ChatGPT conversation JSON file.
        
        Args:
            file_path: Path to the JSON file
            
        Returns:
            Parsed conversation data with enhanced metadata
        """
        if not os.path.exists(file_path):
            self.logger.error(f"File not found: {file_path}")
            return {}
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return self.parse_conversation(data)
            
        except json.JSONDecodeError as e:
            self.logger.error(f"Error parsing JSON file {file_path}: {e}")
            return {}
        except Exception as e:
            self.logger.error(f"Unexpected error parsing file {file_path}: {e}")
            return {}
    
    def parse_conversation(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse a ChatGPT conversation JSON object.
        
        Args:
            conversation: Raw conversation data
            
        Returns:
            Parsed conversation with enhanced metadata
        """
        if not conversation:
            return {}
        
        try:
            # Extract basic metadata
            conversation_id = conversation.get('id', '')
            title = conversation.get('title', 'Untitled')
            create_time = conversation.get('create_time', '')
            update_time = conversation.get('update_time', '')
            
            # Extract model information
            model_info = conversation.get('metadata', {}).get('model_slug', '')
            model_parts = model_info.split('-')
            model = model_parts[0] if model_parts else ''
            model_version = model_parts[1] if len(model_parts) > 1 else ''
            
            # Extract and process messages
            messages = self._extract_messages(conversation)
            
            # Extract full text
            full_text = ' '.join([msg.get('text', '') for msg in messages])
            
            # Extract enhanced metadata
            enhanced_metadata = self._extract_enhanced_metadata(conversation)
            
            # Construct result
            result = {
                'id': conversation_id,
                'title': title,
                'create_time': create_time,
                'update_time': update_time,
                'model': model,
                'model_version': model_version,
                'messages': messages,
                'full_text': full_text,
                'metadata': enhanced_metadata
            }
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error parsing conversation: {e}")
            return {}
    
    def _extract_messages(self, conversation: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract messages from conversation in chronological order.
        
        Args:
            conversation: Raw conversation data
            
        Returns:
            List of processed message dictionaries
        """
        messages = []
        
        try:
            # Get the current node
            current_node = conversation.get('current_node')
            if not current_node:
                return messages
            
            # Get the mapping of nodes
            mapping = conversation.get('mapping', {})
            if not mapping:
                return messages
            
            # Traverse the conversation tree to extract messages in order
            message_ids = []
            node_id = current_node
            
            # First, collect message IDs by traversing backwards
            while node_id:
                node = mapping.get(node_id, {})
                message_ids.append(node_id)
                node_id = node.get('parent')
            
            # Reverse to get chronological order
            message_ids.reverse()
            
            # Process each message
            for msg_id in message_ids:
                node = mapping.get(msg_id, {})
                message = node.get('message', {})
                
                if not message:
                    continue
                
                # Extract basic message data
                role = message.get('author', {}).get('role', '')
                content = message.get('content', {}).get('parts', [''])[0]
                create_time = message.get('create_time', '')
                
                # Process content
                processed_content = self._process_message_content(content, role)
                
                # Add to messages list
                messages.append({
                    'id': msg_id,
                    'role': role,
                    'text': processed_content,
                    'create_time': create_time
                })
            
            return messages
            
        except Exception as e:
            self.logger.error(f"Error extracting messages: {e}")
            return messages
    
    def _process_message_content(self, content: str, role: str) -> str:
        """
        Process message content for better readability and analysis.
        
        Args:
            content: Raw message content
            role: Message role (user or assistant)
            
        Returns:
            Processed content
        """
        if not content:
            return ""
        
        # Remove any special formatting characters
        processed = content
        
        # Clean up code blocks for better analysis
        processed = re.sub(r'```\w*\n', '```\n', processed)
        
        return processed
    
    def _extract_enhanced_metadata(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract enhanced metadata from the conversation focused on neurodivergent markers.
        
        Args:
            conversation: Raw conversation data
            
        Returns:
            Dictionary of enhanced metadata
        """
        metadata = {}
        
        try:
            # Extract basic metrics
            messages = self._extract_messages(conversation)
            user_messages = [msg for msg in messages if msg.get('role') == 'user']
            assistant_messages = [msg for msg in messages if msg.get('role') == 'assistant']
            
            # Message counts
            metadata['message_count'] = len(messages)
            metadata['user_message_count'] = len(user_messages)
            metadata['assistant_message_count'] = len(assistant_messages)
            
            # Message length metrics
            user_lengths = [len(msg.get('text', '')) for msg in user_messages]
            assistant_lengths = [len(msg.get('text', '')) for msg in assistant_messages]
            
            metadata['avg_user_message_length'] = sum(user_lengths) / len(user_lengths) if user_lengths else 0
            metadata['avg_assistant_message_length'] = sum(assistant_lengths) / len(assistant_lengths) if assistant_lengths else 0
            metadata['max_user_message_length'] = max(user_lengths) if user_lengths else 0
            metadata['max_assistant_message_length'] = max(assistant_lengths) if assistant_lengths else 0
            
            # Time-based metrics
            if len(messages) >= 2:
                try:
                    first_time = datetime.fromisoformat(messages[0].get('create_time', '').replace('Z', '+00:00'))
                    last_time = datetime.fromisoformat(messages[-1].get('create_time', '').replace('Z', '+00:00'))
                    duration = (last_time - first_time).total_seconds()
                    metadata['conversation_duration_seconds'] = duration
                    
                    if len(messages) > 2:
                        # Calculate average response time
                        response_times = []
                        for i in range(1, len(messages)):
                            current_time = datetime.fromisoformat(messages[i].get('create_time', '').replace('Z', '+00:00'))
                            prev_time = datetime.fromisoformat(messages[i-1].get('create_time', '').replace('Z', '+00:00'))
                            response_time = (current_time - prev_time).total_seconds()
                            response_times.append(response_time)
                        
                        metadata['avg_response_time_seconds'] = sum(response_times) / len(response_times)
                except (ValueError, TypeError) as e:
                    self.logger.warning(f"Error calculating time-based metrics: {e}")
            
            # Content-based metrics
            full_text = ' '.join([msg.get('text', '') for msg in messages])
            
            # Word count
            metadata['word_count'] = len(full_text.split())
            
            # Complexity estimate
            metadata['complexity_score'] = self._estimate_complexity(full_text)
            
            # Detect special patterns
            metadata['contains_code'] = 1 if '```' in full_text else 0
            metadata['contains_lists'] = 1 if any(line.strip().startswith(('-', '*', '1.')) for line in full_text.split('\n')) else 0
            metadata['contains_questions'] = 1 if '?' in full_text else 0
            
            return metadata
            
        except Exception as e:
            self.logger.error(f"Error extracting enhanced metadata: {e}")
            return metadata
    
    def _estimate_complexity(self, text: str) -> float:
        """
        Estimate cognitive complexity of text.
        
        A simple metric based on:
        - Average sentence length
        - Average word length
        - Presence of technical terms
        - Presence of complex structures (code, lists, etc.)
        
        Args:
            text: Text to analyze
            
        Returns:
            Complexity score between 0 and 1
        """
        if not text:
            return 0.0
        
        try:
            # Split into sentences (simple approach)
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if s.strip()]
            
            if not sentences:
                return 0.0
            
            # Calculate average sentence length
            sentence_lengths = [len(s.split()) for s in sentences]
            avg_sentence_length = sum(sentence_lengths) / len(sentence_lengths)
            
            # Calculate average word length
            words = text.split()
            avg_word_length = sum(len(word) for word in words) / len(words) if words else 0
            
            # Check for technical indicators
            technical_indicators = [
                '```', 'function', 'class', 'import', 'def ', 'return', 'const', 'var', 'let',
                'algorithm', 'database', 'query', 'API', 'interface', 'implementation'
            ]
            technical_score = sum(1 for indicator in technical_indicators if indicator in text) / len(technical_indicators)
            
            # Check for complex structures
            has_code = 1 if '```' in text else 0
            has_lists = 1 if any(line.strip().startswith(('-', '*', '1.')) for line in text.split('\n')) else 0
            has_tables = 1 if '|' in text and '-|-' in text else 0
            structure_score = (has_code + has_lists + has_tables) / 3
            
            # Normalize sentence length (consider anything over 25 words as complex)
            normalized_sentence_length = min(avg_sentence_length / 25, 1.0)
            
            # Normalize word length (consider anything over 7 chars as complex)
            normalized_word_length = min(avg_word_length / 7, 1.0)
            
            # Calculate final score with weights
            complexity_score = (
                normalized_sentence_length * 0.3 +
                normalized_word_length * 0.2 +
                technical_score * 0.3 +
                structure_score * 0.2
            )
            
            return complexity_score
            
        except Exception as e:
            self.logger.warning(f"Error estimating complexity: {e}")
            return 0.0
    
    def export_to_markdown(self, conversation: Dict[str, Any], output_path: str) -> bool:
        """
        Export a parsed conversation to a Markdown file.
        
        Args:
            conversation: Parsed conversation data
            output_path: Path for the output Markdown file
            
        Returns:
            True if successful, False otherwise
        """
        if not conversation:
            self.logger.error("Cannot export empty conversation")
            return False
        
        try:
            # Extract basic metadata
            title = conversation.get('title', 'Untitled Conversation')
            create_date = conversation.get('create_time', '').split('T')[0]
            messages = conversation.get('messages', [])
            
            # Create markdown content
            markdown = f"""---
title: {title}
date: {create_date}
model: {conversation.get('model', 'unknown')}
tags:
- chatgpt
---

# {title}

**Date:** {create_date}  
**Model:** {conversation.get('model', 'unknown')} {conversation.get('model_version', '')}

"""
            
            # Add messages
            for msg in messages:
                role = msg.get('role', '')
                text = msg.get('text', '')
                
                if role == 'user':
                    markdown += f"\n## User\n\n{text}\n"
                elif role == 'assistant':
                    markdown += f"\n## ChatGPT\n\n{text}\n"
            
            # Write to file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(markdown)
            
            self.logger.info(f"Conversation exported to {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error exporting conversation to Markdown: {e}")
            return False
```

## Helper Functions for JSON Parsing

```python
def parse_json_file(file_path: str, log_level=logging.INFO) -> Dict[str, Any]:
    """
    Parse a ChatGPT conversation JSON file.
    
    Args:
        file_path: Path to the JSON file
        log_level: Logging level
        
    Returns:
        Parsed conversation data with enhanced metadata
    """
    parser = ChatGPTJSONParser(log_level=log_level)
    return parser.parse_file(file_path)

def parse_json_directory(directory_path: str, output_db: Optional[str] = None, log_level=logging.INFO) -> List[Dict[str, Any]]:
    """
    Parse all JSON files in a directory.
    
    Args:
        directory_path: Path to directory containing JSON files
        output_db: Optional path to SQLite database for storing results
        log_level: Logging level
        
    Returns:
        List of parsed conversations
    """
    if not os.path.isdir(directory_path):
        logging.error(f"Directory not found: {directory_path}")
        return []
    
    parser = ChatGPTJSONParser(log_level=log_level)
    conversations = []
    
    # Connect to database if provided
    conn = None
    if output_db:
        try:
            import sqlite3
            conn = sqlite3.connect(output_db)
            cursor = conn.cursor()
            
            # Create tables if they don't exist
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                title TEXT,
                create_time TEXT,
                update_time TEXT,
                model TEXT,
                model_version TEXT,
                full_text TEXT
            )
            ''')
            
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY,
                conversation_id TEXT,
                message_id TEXT,
                role TEXT,
                create_time TEXT,
                text TEXT,
                FOREIGN KEY (conversation_id) REFERENCES conversations(id)
            )
            ''')
            
            conn.commit()
        except Exception as e:
            logging.error(f"Error setting up database: {e}")
            conn = None
    
    # Process each JSON file
    for filename in os.listdir(directory_path):
        if filename.endswith('.json'):
            file_path = os.path.join(directory_path, filename)
            logging.info(f"Processing {file_path}")
            
            conversation = parser.parse_file(file_path)
            if conversation:
                conversations.append(conversation)
                
                # Store in database if connected
                if conn:
                    try:
                        cursor = conn.cursor()
                        
                        # Insert conversation
                        cursor.execute('''
                        INSERT OR REPLACE INTO conversations (id, title, create_time, update_time, model, model_version, full_text)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            conversation.get('id', ''),
                            conversation.get('title', ''),
                            conversation.get('create_time', ''),
                            conversation.get('update_time', ''),
                            conversation.get('model', ''),
                            conversation.get('model_version', ''),
                            conversation.get('full_text', '')
                        ))
                        
                        # Insert messages
                        for msg in conversation.get('messages', []):
                            cursor.execute('''
                            INSERT INTO messages (conversation_id, message_id, role, create_time, text)
                            VALUES (?, ?, ?, ?, ?)
                            ''', (
                                conversation.get('id', ''),
                                msg.get('id', ''),
                                msg.get('role', ''),
                                msg.get('create_time', ''),
                                msg.get('text', '')
                            ))
                        
                        conn.commit()
                    except Exception as e:
                        logging.error(f"Error storing conversation in database: {e}")
                        conn.rollback()
    
    # Close database connection
    if conn:
        conn.close()
    
    return conversations

def export_conversations_to_markdown(conversations: List[Dict[str, Any]], output_dir: str) -> int:
    """
    Export a list of conversations to Markdown files.
    
    Args:
        conversations: List of parsed conversations
        output_dir: Directory to save Markdown files
        
    Returns:
        Number of successfully exported conversations
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    parser = ChatGPTJSONParser()
    success_count = 0
    
    for conv in conversations:
        conv_id = conv.get('id', '')
        if not conv_id:
            continue
        
        output_path = os.path.join(output_dir, f"{conv_id}.md")
        if parser.export_to_markdown(conv, output_path):
            success_count += 1
    
    return success_count
```
