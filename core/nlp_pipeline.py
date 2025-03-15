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
