#!/usr/bin/env python3
"""
Pattern Analyzer for ChatGPT Data Processor

This module provides pattern analysis capabilities specifically designed for 
neurodivergent-focused conversation analysis, including:
- Special interest detection
- Hyperfocus pattern recognition
- Topic shift analysis
- Emotional pattern detection
- Executive function metrics extraction
"""

import sqlite3
import logging
import json
import re
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from collections import Counter
from datetime import datetime, timedelta


class PatternAnalyzer:
    """Analyzes conversation patterns with neurodivergent-specific metrics."""
    
    def __init__(self, db_path: str, log_level=logging.INFO):
        """
        Initialize the pattern analyzer.
        
        Args:
            db_path: Path to the SQLite database file
            log_level: Logging level
        """
        self.db_path = db_path
        self.logger = logging.getLogger("chatgpt_pattern_analyzer")
        self.logger.setLevel(log_level)
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        
        # Regular expression patterns for various indicators
        self.patterns = {
            'hyperfocus': [
                r'(tell me more|deep dive|details|expand on|elaborate)',
                r'(fascinating|interested|intriguing|captivating)',
                r'(actually|specifically|precisely|exactly|in particular)'
            ],
            'uncertainty': [
                r'(maybe|perhaps|possibly|not sure|might|could be|uncertain)',
                r'(confused|unclear|ambiguous|vague)',
                r'(\?{2,}|\.{3,})'
            ],
            'sensory': {
                'visual': [
                    r'(see|look|appear|vision|color|bright|dark|light|image)',
                    r'(visual|picture|scene|view|observe)'
                ],
                'auditory': [
                    r'(hear|sound|noise|loud|quiet|volume|audio)',
                    r'(music|voice|tone|silence)'
                ],
                'tactile': [
                    r'(feel|touch|texture|rough|smooth|soft|hard)',
                    r'(physical|sensation|pressure|temperature)'
                ]
            }
        }
    
    def analyze_conversation(self, conversation_id: str) -> Dict[str, Any]:
        """
        Perform comprehensive pattern analysis on a conversation.
        
        Args:
            conversation_id: The ID of the conversation to analyze
            
        Returns:
            Dictionary of analysis results
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get conversation data
            cursor.execute(
                "SELECT * FROM conversations WHERE conversation_id = ?", 
                (conversation_id,)
            )
            conversation = cursor.fetchone()
            
            if not conversation:
                self.logger.error(f"Conversation {conversation_id} not found")
                return {"error": "Conversation not found"}
            
            # Get all messages in this conversation
            cursor.execute(
                "SELECT * FROM messages WHERE conversation_id = ? ORDER BY create_time", 
                (conversation['id'],)
            )
            messages = cursor.fetchall()
            
            # Perform various analyses
            results = {
                "conversation_id": conversation_id,
                "title": conversation['title'],
                "message_count": len(messages),
                "hyperfocus_metrics": self._analyze_hyperfocus(messages),
                "topic_metrics": self._analyze_topic_shifts(messages),
                "emotional_metrics": self._analyze_emotional_patterns(messages),
                "sensory_metrics": self._analyze_sensory_patterns(messages),
                "executive_function_metrics": self._analyze_executive_function(messages)
            }
            
            # Update the database with analysis results
            self._update_analysis_results(conversation['id'], results)
            
            conn.close()
            return results
            
        except Exception as e:
            self.logger.error(f"Error analyzing conversation: {e}")
            if conn:
                conn.close()
            return {"error": str(e)}
    
    def _analyze_hyperfocus(self, messages: List[sqlite3.Row]) -> Dict[str, Any]:
        """Analyze hyperfocus indicators in the conversation."""
        indicators = 0
        segments = []
        current_segment = {"start": 0, "count": 0}
        
        for i, msg in enumerate(messages):
            content = msg['content']
            msg_indicators = 0
            
            # Check for hyperfocus patterns
            for pattern in self.patterns['hyperfocus']:
                matches = re.findall(pattern, content, re.IGNORECASE)
                msg_indicators += len(matches)
            
            indicators += msg_indicators
            
            # Track segments of hyperfocus
            if msg_indicators > 2:  # Threshold for potential hyperfocus
                if current_segment["count"] == 0:
                    current_segment["start"] = i
                current_segment["count"] += 1
            elif current_segment["count"] > 0:
                if current_segment["count"] >= 3:  # Minimum segment length
                    segments.append(dict(current_segment))
                current_segment = {"start": 0, "count": 0}
        
        # Add final segment if exists
        if current_segment["count"] >= 3:
            segments.append(dict(current_segment))
        
        return {
            "total_indicators": indicators,
            "hyperfocus_segments": len(segments),
            "segments": segments,
            "hyperfocus_score": self._calculate_hyperfocus_score(indicators, len(messages), segments)
        }
    
    def _analyze_topic_shifts(self, messages: List[sqlite3.Row]) -> Dict[str, Any]:
        """Analyze topic shifts in the conversation."""
        # Implementation would include NLP-based topic detection
        # For this skeleton, we'll return a placeholder
        return {
            "topic_shifts": len(messages) // 5,  # Placeholder logic
            "main_topics": ["placeholder"],
            "topic_stability": 0.7  # Placeholder score
        }
    
    def _analyze_emotional_patterns(self, messages: List[sqlite3.Row]) -> Dict[str, Any]:
        """Analyze emotional patterns in the conversation."""
        # Implementation would include sentiment analysis
        # For this skeleton, we'll return a placeholder
        return {
            "emotional_intensity": 0.6,  # Placeholder score
            "emotional_variance": 0.3,  # Placeholder score
            "primary_emotions": ["neutral", "interest"]  # Placeholder
        }
    
    def _analyze_sensory_patterns(self, messages: List[sqlite3.Row]) -> Dict[str, Any]:
        """Analyze sensory descriptors in the conversation."""
        sensory_counts = {
            "visual": 0,
            "auditory": 0,
            "tactile": 0
        }
        
        for msg in messages:
            content = msg['content']
            
            for sense, patterns in self.patterns['sensory'].items():
                for pattern in patterns:
                    matches = re.findall(pattern, content, re.IGNORECASE)
                    sensory_counts[sense] += len(matches)
        
        total = sum(sensory_counts.values())
        
        return {
            "total_sensory_descriptors": total,
            "sensory_breakdown": sensory_counts,
            "dominant_sensory_mode": max(sensory_counts, key=sensory_counts.get) if total > 0 else "none"
        }
    
    def _analyze_executive_function(self, messages: List[sqlite3.Row]) -> Dict[str, Any]:
        """Analyze executive function indicators in the conversation."""
        # This would include task identification and planning metrics
        # For this skeleton, we'll return a placeholder
        return {
            "task_count": self._extract_tasks(messages),
            "planning_indicators": 3,  # Placeholder
            "organization_score": 0.7  # Placeholder
        }
    
    def _extract_tasks(self, messages: List[sqlite3.Row]) -> int:
        """Extract potential tasks from messages."""
        task_count = 0
        task_patterns = [
            r"(need to|have to|must|should) (do|complete|finish|start)",
            r"(task|todo|to-do|to do)",
            r"(remember to|don't forget to|make sure to)"
        ]
        
        for msg in messages:
            content = msg['content']
            for pattern in task_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                task_count += len(matches)
        
        return task_count
    
    def _calculate_hyperfocus_score(self, indicators: int, message_count: int, segments: List[Dict]) -> float:
        """Calculate a normalized hyperfocus score."""
        if message_count == 0:
            return 0.0
        
        base_score = min(1.0, indicators / (message_count * 2))
        segment_multiplier = 1.0 + (0.1 * len(segments))
        
        return min(1.0, base_score * segment_multiplier)
    
    def _update_analysis_results(self, conversation_id: int, results: Dict[str, Any]) -> None:
        """Update the database with analysis results."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Update conversations table
            cursor.execute("""
                UPDATE conversations SET 
                    hyperfocus_indicators = ?,
                    topic_shifts = ?,
                    emotional_intensity = ?,
                    sensory_descriptors_count = ?,
                    visual_descriptor_count = ?,
                    auditory_descriptor_count = ?,
                    tactile_descriptor_count = ?,
                    last_analyzed = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (
                results["hyperfocus_metrics"]["total_indicators"],
                results["topic_metrics"]["topic_shifts"],
                results["emotional_metrics"]["emotional_intensity"],
                results["sensory_metrics"]["total_sensory_descriptors"],
                results["sensory_metrics"]["sensory_breakdown"]["visual"],
                results["sensory_metrics"]["sensory_breakdown"]["auditory"],
                results["sensory_metrics"]["sensory_breakdown"]["tactile"],
                conversation_id
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            self.logger.error(f"Error updating analysis results: {e}")
            if conn:
                conn.rollback()
                conn.close()


if __name__ == "__main__":
    # Simple test code
    analyzer = PatternAnalyzer("path/to/database.db")
    print("Pattern analyzer initialized. Use analyzer.analyze_conversation(conversation_id) to analyze a conversation.")
