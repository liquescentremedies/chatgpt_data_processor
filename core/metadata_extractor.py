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
