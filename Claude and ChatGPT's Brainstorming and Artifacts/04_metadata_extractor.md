# Enhanced Metadata Extractor for ChatGPT Data

This file contains the code for the enhanced metadata extractor, extracted from the brainstorming files. The extractor is designed to identify neurodivergent-relevant patterns in ChatGPT conversations.

## MetadataExtractor Class

```python
#!/usr/bin/env python3
"""
Enhanced Metadata Extractor for ChatGPT Data Processor

This module provides functionality for extracting detailed metadata from ChatGPT conversations,
with a focus on identifying patterns relevant to neurodivergent users.
"""

import re
import logging
from typing import List, Dict, Any, Optional
from collections import Counter
import json
from datetime import datetime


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
        
        # Initialize pattern dictionaries
        self._init_patterns()
    
    def _init_patterns(self):
        """Initialize pattern dictionaries for metadata extraction."""
        # Cognitive pattern markers
        self.cognitive_patterns = {
            'detailed_thinking': [
                r'\bdetail(ed|s)?\b', r'\bspecific(s|ally)?\b', r'\bprecise(ly)?\b',
                r'\bthorough(ly)?\b', r'\bcomprehensive(ly)?\b'
            ],
            'pattern_recognition': [
                r'\bpattern(s)?\b', r'\bconnection(s)?\b', r'\brelationship(s)?\b',
                r'\bcorrelation(s)?\b', r'\bsimilarit(y|ies)\b'
            ],
            'hyperfocus': [
                r'\bfocus(ed)?\b', r'\bconcentrat(e|ion)\b', r'\bimmersed\b',
                r'\bengrossed\b', r'\bdeep dive\b', r'\bhours\b'
            ],
            'systems_thinking': [
                r'\bsystem(s|atic(ally)?)?\b', r'\bframework(s)?\b', r'\bstructure(d)?\b',
                r'\borganiz(e|ed|ation)\b', r'\bprocess(es)?\b'
            ],
            'black_white_thinking': [
                r'\balways\b', r'\bnever\b', r'\bcompletely\b', r'\btotally\b',
                r'\babsolutely\b', r'\bperfect(ly)?\b', r'\bimpossible\b'
            ],
            'logical_reasoning': [
                r'\blogic(al(ly)?)?\b', r'\breason(ing)?\b', r'\brational(ly|ity)?\b',
                r'\banalysis\b', r'\bdeduction\b', r'\binference\b'
            ]
        }
        
        # Emotional pattern markers
        self.emotional_patterns = {
            'emotional_intensity': [
                r'\boverwhelm(ed|ing)?\b', r'\bintense(ly|ity)?\b', r'\bextreme(ly)?\b',
                r'\bpowerful(ly)?\b', r'\bstrong(ly)?\b'
            ],
            'emotional_regulation': [
                r'\bcalm(ing|ly)?\b', r'\bregulat(e|ion)\b', r'\bmanag(e|ing)\b',
                r'\bcop(e|ing)\b', r'\bcontrol(ling)?\b'
            ],
            'alexithymia': [
                r'\bdifficult(y)? (to )?(identify|describe|understand) (my )?feelings\b',
                r'\bconfused about (my )?emotions\b', r'\bdon\'t know (how|what) (I\'m )?feeling\b'
            ],
            'rejection_sensitivity': [
                r'\brejected\b', r'\bcriticized\b', r'\bjudged\b', r'\bdisapproval\b',
                r'\bafraid of (being )?(rejected|criticized|judged)\b'
            ],
            'empathy': [
                r'\bempathy\b', r'\bunderstand(ing)? (others|people)\b', r'\bperspective\b',
                r'\bcompassion(ate)?\b', r'\bsympathy\b'
            ]
        }
        
        # Executive function markers
        self.executive_function_patterns = {
            'planning': [
                r'\bplan(ning|ned)?\b', r'\bschedul(e|ing)\b', r'\borganiz(e|ing)\b',
                r'\bstrateg(y|ize|izing)\b', r'\bpreparation\b'
            ],
            'time_management': [
                r'\btime management\b', r'\bdeadline(s)?\b', r'\bpunctual(ity)?\b',
                r'\bdelay(ed|s)?\b', r'\bprocrastinat(e|ion)\b', r'\blate\b'
            ],
            'task_initiation': [
                r'\bstart(ing)?\b', r'\bbegin(ning)?\b', r'\binitiat(e|ing)\b',
                r'\bkickstart\b', r'\bmotivation\b', r'\bdifficult(y)? (to )?start\b'
            ],
            'working_memory': [
                r'\bforget(ting|ful)?\b', r'\bremember(ing)?\b', r'\bmemory\b',
                r'\bkeep(ing)? (in mind|track)\b', r'\bhold(ing)? (information|thoughts)\b'
            ],
            'organization': [
                r'\borganiz(e|ed|ation)\b', r'\bstructure(d)?\b', r'\bsystem(atic)?\b',
                r'\border(ly)?\b', r'\bclutter(ed)?\b', r'\bmess(y)?\b'
            ],
            'prioritization': [
                r'\bpriorit(y|ies|ize|izing)\b', r'\bimportant\b', r'\burgent\b',
                r'\branking\b', r'\bfocus on what matters\b'
            ],
            'task_switching': [
                r'\bswitch(ing)?\b', r'\btransition(ing)?\b', r'\bshift(ing)?\b',
                r'\bmultitask(ing)?\b', r'\bcontext switch(ing)?\b'
            ]
        }
        
        # Special interest markers
        self.special_interest_patterns = [
            r'\bpassion(ate)? about\b', r'\bspecial interest\b', r'\bhyperfixation\b',
            r'\bobsess(ed|ion) with\b', r'\bfascinat(ed|ion) (with|by)\b',
            r'\blove learning about\b', r'\bintense(ly)? interested\b',
            r'\bspend (a lot of )?time (studying|researching|learning)\b'
        ]
    
    def extract_metadata(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract enhanced metadata from a conversation.
        
        Args:
            conversation: Parsed conversation data
            
        Returns:
            Dictionary with extracted metadata
        """
        if not conversation:
            return {}
        
        try:
            metadata = {
                'conversation_id': conversation.get('id', ''),
                'basic_metrics': self._extract_basic_metrics(conversation),
                'cognitive_markers': self._extract_cognitive_markers(conversation),
                'emotional_markers': self._extract_emotional_markers(conversation),
                'executive_function': self._extract_executive_function(conversation),
                'special_interests': self._extract_special_interests(conversation),
                'complexity_metrics': self._extract_complexity_metrics(conversation)
            }
            
            return metadata
            
        except Exception as e:
            self.logger.error(f"Error extracting metadata: {e}")
            return {}
    
    def _extract_basic_metrics(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """Extract basic metrics from the conversation."""
        metrics = {}
        
        try:
            # Message counts
            messages = conversation.get('messages', [])
            metrics['message_count'] = len(messages)
            metrics['user_message_count'] = sum(1 for msg in messages if msg.get('role') == 'user')
            metrics['assistant_message_count'] = sum(1 for msg in messages if msg.get('role') == 'assistant')
            
            # Text length metrics
            full_text = conversation.get('full_text', '')
            metrics['character_count'] = len(full_text)
            metrics['word_count'] = len(full_text.split())
            
            # Average message lengths
            user_messages = [msg for msg in messages if msg.get('role') == 'user']
            assistant_messages = [msg for msg in messages if msg.get('role') == 'assistant']
            
            user_lengths = [len(msg.get('text', '').split()) for msg in user_messages]
            assistant_lengths = [len(msg.get('text', '').split()) for msg in assistant_messages]
            
            metrics['avg_user_message_length'] = sum(user_lengths) / len(user_lengths) if user_lengths else 0
            metrics['avg_assistant_message_length'] = sum(assistant_lengths) / len(assistant_lengths) if assistant_lengths else 0
            
            # Time-based metrics
            if len(messages) >= 2:
                try:
                    first_time = datetime.fromisoformat(messages[0].get('create_time', '').replace('Z', '+00:00'))
                    last_time = datetime.fromisoformat(messages[-1].get('create_time', '').replace('Z', '+00:00'))
                    duration = (last_time - first_time).total_seconds()
                    metrics['conversation_duration_seconds'] = duration
                except (ValueError, TypeError):
                    pass
            
            # Content type metrics
            metrics['contains_code'] = 1 if '```' in full_text else 0
            metrics['contains_lists'] = 1 if any(line.strip().startswith(('-', '*', '1.')) for line in full_text.split('\n')) else 0
            metrics['contains_questions'] = 1 if '?' in full_text else 0
            
            return metrics
            
        except Exception as e:
            self.logger.warning(f"Error extracting basic metrics: {e}")
            return metrics
    
    def _extract_cognitive_markers(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """Extract markers related to cognitive patterns."""
        messages = conversation.get('messages', [])
        
        markers = {
            'detailed_thinking': 0,
            'pattern_recognition': 0,
            'hyperfocus': 0,
            'systems_thinking': 0,
            'black_white_thinking': 0,
            'logical_reasoning': 0
        }
        
        try:
            # Focus on user messages for cognitive patterns
            user_text = ' '.join([msg.get('text', '') for msg in messages if msg.get('role') == 'user'])
            
            # Check for each pattern
            for pattern_name, regex_list in self.cognitive_patterns.items():
                count = 0
                for regex in regex_list:
                    count += len(re.findall(regex, user_text, re.IGNORECASE))
                
                # Normalize by text length
                word_count = len(user_text.split())
                normalized_count = count / (word_count / 100) if word_count > 0 else 0
                markers[pattern_name] = normalized_count
            
            # Calculate overall cognitive style scores
            markers['detail_oriented_score'] = (markers['detailed_thinking'] + markers['systems_thinking']) / 2
            markers['pattern_thinking_score'] = (markers['pattern_recognition'] + markers['logical_reasoning']) / 2
            markers['focus_intensity_score'] = markers['hyperfocus']
            markers['black_white_score'] = markers['black_white_thinking']
            
            return markers
            
        except Exception as e:
            self.logger.warning(f"Error extracting cognitive markers: {e}")
            return markers
    
    def _extract_emotional_markers(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """Extract markers related to emotional states."""
        messages = conversation.get('messages', [])
        
        markers = {
            'emotional_intensity': 0,
            'emotional_regulation': 0,
            'alexithymia': 0,
            'rejection_sensitivity': 0,
            'empathy': 0
        }
        
        try:
            # Focus on user messages for emotional patterns
            user_text = ' '.join([msg.get('text', '') for msg in messages if msg.get('role') == 'user'])
            
            # Check for each pattern
            for pattern_name, regex_list in self.emotional_patterns.items():
                count = 0
                for regex in regex_list:
                    count += len(re.findall(regex, user_text, re.IGNORECASE))
                
                # Normalize by text length
                word_count = len(user_text.split())
                normalized_count = count / (word_count / 100) if word_count > 0 else 0
                markers[pattern_name] = normalized_count
            
            # Calculate overall emotional metrics
            markers['emotional_awareness_score'] = 1.0 - (markers['alexithymia'] / 10 if markers['alexithymia'] < 10 else 1.0)
            markers['emotional_sensitivity_score'] = (markers['emotional_intensity'] + markers['rejection_sensitivity']) / 2
            markers['emotional_regulation_score'] = markers['emotional_regulation']
            
            return markers
            
        except Exception as e:
            self.logger.warning(f"Error extracting emotional markers: {e}")
            return markers
    
    def _extract_executive_function(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """Extract markers related to executive function."""
        messages = conversation.get('messages', [])
        
        markers = {
            'planning': 0,
            'time_management': 0,
            'task_initiation': 0,
            'working_memory': 0,
            'organization': 0,
            'prioritization': 0,
            'task_switching': 0
        }
        
        try:
            # Focus on user messages for executive function patterns
            user_text = ' '.join([msg.get('text', '') for msg in messages if msg.get('role') == 'user'])
            
            # Check for each pattern
            for pattern_name, regex_list in self.executive_function_patterns.items():
                count = 0
                for regex in regex_list:
                    count += len(re.findall(regex, user_text, re.IGNORECASE))
                
                # Normalize by text length
                word_count = len(user_text.split())
                normalized_count = count / (word_count / 100) if word_count > 0 else 0
                markers[pattern_name] = normalized_count
            
            # Extract task-related information
            task_markers = self._extract_task_markers(user_text)
            markers.update(task_markers)
            
            # Calculate overall executive function scores
            markers['planning_organization_score'] = (markers['planning'] + markers['organization']) / 2
            markers['time_management_score'] = markers['time_management']
            markers['task_management_score'] = (markers['task_initiation'] + markers['prioritization']) / 2
            markers['cognitive_flexibility_score'] = markers['task_switching']
            
            return markers
            
        except Exception as e:
            self.logger.warning(f"Error extracting executive function markers: {e}")
            return markers
    
    def _extract_task_markers(self, text: str) -> Dict[str, Any]:
        """Extract task-related markers from text."""
        markers = {
            'tasks_mentioned': 0,
            'deadlines_mentioned': 0,
            'todo_lists_present': 0
        }
        
        try:
            # Detect tasks
            task_patterns = [
                r'need to (do|complete|finish)', r'have to (do|complete|finish)',
                r'todo', r'to-do', r'task list', r'checklist'
            ]
            
            for pattern in task_patterns:
                markers['tasks_mentioned'] += len(re.findall(pattern, text, re.IGNORECASE))
            
            # Detect deadlines
            deadline_patterns = [
                r'deadline', r'due (date|by)', r'by (monday|tuesday|wednesday|thursday|friday|saturday|sunday)',
                r'by (tomorrow|next week|month)', r'due (tomorrow|soon)'
            ]
            
            for pattern in deadline_patterns:
                markers['deadlines_mentioned'] += len(re.findall(pattern, text, re.IGNORECASE))
            
            # Detect to-do lists
            if any(line.strip().startswith(('-', '*', '1.', '[ ]', '[x]')) for line in text.split('\n')):
                markers['todo_lists_present'] = 1
            
            return markers
            
        except Exception as e:
            self.logger.warning(f"Error extracting task markers: {e}")
            return markers
    
    def _extract_special_interests(self, conversation: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract potential special interests from the conversation."""
        messages = conversation.get('messages', [])
        interests = []
        
        try:
            # Focus on user messages
            user_text = ' '.join([msg.get('text', '') for msg in messages if msg.get('role') == 'user'])
            
            # Look for special interest markers
            potential_interests = []
            
            for pattern in self.special_interest_patterns:
                matches = re.finditer(pattern, user_text, re.IGNORECASE)
                
                for match in matches:
                    # Extract the sentence containing the match
                    start = max(0, user_text.rfind('.', 0, match.start()) + 1)
                    end = user_text.find('.', match.end())
                    if end == -1:
                        end = len(user_text)
                    
                    sentence = user_text[start:end].strip()
                    
                    # Try to extract the actual interest
                    interest_name = self._extract_interest_from_sentence(sentence, match.group(0))
                    if interest_name:
                        potential_interests.append({
                            'name': interest_name,
                            'context': sentence,
                            'pattern': match.group(0)
                        })
            
            # Deduplicate interests
            seen_interests = set()
            for interest in potential_interests:
                name = interest['name'].lower()
                if name not in seen_interests:
                    seen_interests.add(name)
                    interests.append(interest)
            
            return interests
            
        except Exception as e:
            self.logger.warning(f"Error extracting special interests: {e}")
            return interests
    
    def _extract_interest_from_sentence(self, sentence: str, pattern: str) -> str:
        """Extract the actual interest from a sentence containing a special interest pattern."""
        try:
            # Common patterns for extracting interests
            if 'about' in pattern:
                # For patterns like "passionate about X" or "fascinated by X"
                after_pattern = sentence[sentence.find(pattern) + len(pattern):].strip()
                words = after_pattern.split()
                if words:
                    # Take up to 3 words after the pattern
                    return ' '.join(words[:3]).strip('.,;:!?')
            elif 'with' in pattern or 'by' in pattern:
                # For patterns like "obsessed with X"
                after_pattern = sentence[sentence.find(pattern) + len(pattern):].strip()
                words = after_pattern.split()
                if words:
                    # Take up to 3 words after the pattern
                    return ' '.join(words[:3]).strip('.,;:!?')
            elif 'interest' in pattern:
                # For "special interest" pattern, look for "in X" or "is X"
                after_pattern = sentence[sentence.find(pattern) + len(pattern):].strip()
                if 'in ' in after_pattern:
                    interest_part = after_pattern[after_pattern.find('in ') + 3:].strip()
                    words = interest_part.split()
                    if words:
                        return ' '.join(words[:3]).strip('.,;:!?')
                elif 'is ' in after_pattern:
                    interest_part = after_pattern[after_pattern.find('is ') + 3:].strip()
                    words = interest_part.split()
                    if words:
                        return ' '.join(words[:3]).strip('.,;:!?')
            
            # Fallback: extract nouns after the pattern
            after_pattern = sentence[sentence.find(pattern) + len(pattern):].strip()
            words = after_pattern.split()
            if words:
                # Simple heuristic: take the first noun phrase (up to 3 words)
                return ' '.join(words[:3]).strip('.,;:!?')
            
            return ""
            
        except Exception as e:
            self.logger.warning(f"Error extracting interest from sentence: {e}")
            return ""
    
    def _extract_complexity_metrics(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """Extract metrics related to conversation complexity."""
        metrics = {}
        
        try:
            full_text = conversation.get('full_text', '')
            if not full_text:
                return metrics
            
            # Split into sentences
            sentences = re.split(r'[.!?]+', full_text)
            sentences = [s.strip() for s in sentences if s.strip()]
            
            if not sentences:
                return metrics
            
            # Calculate sentence length metrics
            sentence_lengths = [len(s.split()) for s in sentences]
            metrics['avg_sentence_length'] = sum(sentence_lengths) / len(sentence_lengths)
            metrics['max_sentence_length'] = max(sentence_lengths)
            
            # Calculate word length metrics
            words = full_text.split()
            word_lengths = [len(word) for word in words]
            metrics['avg_word_length'] = sum(word_lengths) / len(word_lengths) if words else 0
            
            # Calculate vocabulary richness (unique words / total words)
            unique_words = set(word.lower() for word in words)
            metrics['vocabulary_richness'] = len(unique_words) / len(words) if words else 0
            
            # Calculate structural complexity
            metrics['code_blocks_count'] = full_text.count('```')
            metrics['list_items_count'] = sum(1 for line in full_text.split('\n') if line.strip().startswith(('-', '*', '1.')))
            metrics['question_count'] = full_text.count('?')
            
            # Calculate overall complexity score
            metrics['complexity_score'] = (
                min(metrics['avg_sentence_length'] / 20, 1.0) * 0.4 +
                min(metrics['avg_word_length'] / 6, 1.0) * 0.2 +
                metrics['vocabulary_richness'] * 0.2 +
                min((metrics['code_blocks_count'] + metrics['list_items_count']) / 10, 1.0) * 0.2
            )
            
            return metrics
            
        except Exception as e:
            self.logger.warning(f"Error extracting complexity metrics: {e}")
            return metrics
```

## Helper Functions for Metadata Extraction

```python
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

def extract_metadata_batch(conversations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Extract metadata from a batch of conversations.
    
    Args:
        conversations: List of parsed conversations
        
    Returns:
        List of dictionaries with conversation IDs and extracted metadata
    """
    extractor = MetadataExtractor()
    results = []
    
    for conv in conversations:
        metadata = extractor.extract_metadata(conv)
        results.append({
            'id': conv.get('id', ''),
            'metadata': metadata
        })
    
    return results

def identify_special_interests(conversations: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    """
    Identify potential special interests across multiple conversations.
    
    Args:
        conversations: List of parsed conversations
        
    Returns:
        Dictionary mapping interest names to occurrences
    """
    extractor = MetadataExtractor()
    all_interests = {}
    
    for conv in conversations:
        interests = extractor._extract_special_interests(conv)
        for interest in interests:
            name = interest['name'].lower()
            if name in all_interests:
                all_interests[name].append({
                    'conversation_id': conv.get('id', ''),
                    'context': interest['context']
                })
            else:
                all_interests[name] = [{
                    'conversation_id': conv.get('id', ''),
                    'context': interest['context']
                }]
    
    # Sort by frequency
    sorted_interests = {k: v for k, v in sorted(all_interests.items(), key=lambda item: len(item[1]), reverse=True)}
    return sorted_interests

def generate_cognitive_profile(conversations: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Generate a cognitive profile based on patterns across multiple conversations.
    
    Args:
        conversations: List of parsed conversations
        
    Returns:
        Dictionary with cognitive profile metrics
    """
    extractor = MetadataExtractor()
    
    # Aggregate metrics
    cognitive_markers = {
        'detailed_thinking': [],
        'pattern_recognition': [],
        'hyperfocus': [],
        'systems_thinking': [],
        'black_white_thinking': [],
        'logical_reasoning': []
    }
    
    emotional_markers = {
        'emotional_intensity': [],
        'emotional_regulation': [],
        'alexithymia': [],
        'rejection_sensitivity': [],
        'empathy': []
    }
    
    executive_function = {
        'planning': [],
        'time_management': [],
        'task_initiation': [],
        'working_memory': [],
        'organization': [],
        'prioritization': [],
        'task_switching': []
    }
    
    # Extract metrics from each conversation
    for conv in conversations:
        metadata = extractor.extract_metadata(conv)
        
        # Aggregate cognitive markers
        for key in cognitive_markers:
            if key in metadata.get('cognitive_markers', {}):
                cognitive_markers[key].append(metadata['cognitive_markers'][key])
        
        # Aggregate emotional markers
        for key in emotional_markers:
            if key in metadata.get('emotional_markers', {}):
                emotional_markers[key].append(metadata['emotional_markers'][key])
        
        # Aggregate executive function markers
        for key in executive_function:
            if key in metadata.get('executive_function', {}):
                executive_function[key].append(metadata['executive_function'][key])
    
    # Calculate averages
    profile = {
        'cognitive_patterns': {},
        'emotional_patterns': {},
        'executive_function': {}
    }
    
    for key in cognitive_markers:
        values = cognitive_markers[key]
        profile['cognitive_patterns'][key] = sum(values) / len(values) if values else 0
    
    for key in emotional_markers:
        values = emotional_markers[key]
        profile['emotional_patterns'][key] = sum(values) / len(values) if values else 0
    
    for key in executive_function:
        values = executive_function[key]
        profile['executive_function'][key] = sum(values) / len(values) if values else 0
    
    # Calculate overall scores
    profile['detail_oriented_score'] = (profile['cognitive_patterns']['detailed_thinking'] + 
                                       profile['cognitive_patterns']['systems_thinking']) / 2
    
    profile['pattern_thinking_score'] = (profile['cognitive_patterns']['pattern_recognition'] + 
                                        profile['cognitive_patterns']['logical_reasoning']) / 2
    
    profile['emotional_regulation_score'] = profile['emotional_patterns']['emotional_regulation']
    
    profile['planning_organization_score'] = (profile['executive_function']['planning'] + 
                                             profile['executive_function']['organization']) / 2
    
    return profile
```
