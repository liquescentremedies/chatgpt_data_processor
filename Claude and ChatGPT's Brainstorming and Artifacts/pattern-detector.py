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