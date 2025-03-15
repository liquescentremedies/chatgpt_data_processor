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
