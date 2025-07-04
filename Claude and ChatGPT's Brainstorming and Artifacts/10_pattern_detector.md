# Pattern Detector

This component provides specialized pattern detection for neurodivergent-focused analysis, including hyperfocus detection, cognitive state tracking, and executive function markers.

## Key Features

- Hyperfocus pattern detection
- Executive function marker identification
- Emotional regulation analysis
- Social interaction pattern recognition
- Sensory processing pattern detection
- Special interest identification
- Cognitive load estimation
- Communication style analysis

## Implementation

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
```

## Main Functions

The `PatternDetector` class provides the following main functions:

1. `detect_patterns(text)`: Main entry point that analyzes text for all neurodivergent-specific patterns
2. `detect_hyperfocus(text)`: Identifies indicators of hyperfocus in text
3. `detect_executive_function(text)`: Detects executive function markers and potential tasks
4. `detect_emotional_regulation(text)`: Analyzes emotional regulation patterns
5. `detect_social_interaction(text)`: Identifies social interaction patterns
6. `detect_sensory_processing(text)`: Detects sensory processing patterns
7. `detect_special_interests(text)`: Identifies potential special interests
8. `estimate_cognitive_load(text)`: Estimates cognitive load from text complexity
9. `analyze_communication_style(text)`: Analyzes communication style in text

## Usage Example

```python
# Import the pattern detector
from pattern_detector import PatternDetector

# Create a pattern detector
detector = PatternDetector()

# Analyze text for neurodivergent patterns
text = """
I've been researching this topic in extreme detail for the past three days. 
I'm completely fascinated by the intricate connections between different components.
I've created a comprehensive spreadsheet to track all the variables and their relationships.
I keep forgetting to set reminders for meetings though, which is frustrating.
"""

# Detect patterns
results = detector.detect_patterns(text)

# Access specific pattern results
hyperfocus = results['hyperfocus']
executive_function = results['executive_function']

# Print hyperfocus score
print(f"Hyperfocus score: {hyperfocus['hyperfocus_score']}/100 (Confidence: {hyperfocus['confidence']})")

# Print potential tasks
if executive_function['potential_tasks']:
    print("Potential tasks detected:")
    for task in executive_function['potential_tasks']:
        print(f"- {task}")
```

## Integration Points

- **Database Schema**: Stores pattern detection results in the database
- **NLP Pipeline**: Enhances the NLP pipeline with neurodivergent-focused analysis
- **Metadata Extractor**: Provides detailed pattern analysis for metadata extraction
- **Main Application**: Enables neurodivergent-friendly features in the main application
