#!/usr/bin/env python3
"""
Enhanced NLP Pipeline for ChatGPT Data Processor

This module provides advanced NLP capabilities for analyzing ChatGPT conversations,
focusing on features relevant to neurodivergent users, with added embedding support
for semantic analysis and clustering.

Key features:
- Topic extraction with embedding support
- Sentiment analysis
- Cognitive pattern detection
- Interest tracking
- Conversation clustering
- Semantic similarity analysis
"""

import re
import logging
from typing import Dict, List, Any, Optional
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

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False

try:
    import google.generativeai as genai
    GOOGLE_GENAI_AVAILABLE = True
except ImportError:
    GOOGLE_GENAI_AVAILABLE = False


class SimplifiedNLPPipeline:
    """An enhanced NLP pipeline for ChatGPT conversation analysis with embedding support."""
    
    def __init__(self, db_path: Optional[str] = None, embedding_model: str = 'all-MiniLM-L6-v2', log_level=logging.INFO):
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
        
        # Initialize embedding model based on provider
        self.embedding_model = None
        self.embedding_provider = None
        self.embedding_model_name = embedding_model
        
        # Check if this is a Gemini model
        if embedding_model.startswith('models/text-embedding') or embedding_model.startswith('text-embedding'):
            self._init_gemini_embeddings(embedding_model)
        else:
            self._init_sentence_transformer_embeddings(embedding_model)
    
    def _init_gemini_embeddings(self, model_name: str):
        """Initialize Google Gemini embedding model."""
        if not GOOGLE_GENAI_AVAILABLE:
            self.logger.warning("Google GenerativeAI package not available. Install with: pip install google-generativeai")
            return
        
        try:
            # Configure API key from environment variable
            import os
            api_key = os.getenv('GOOGLE_API_KEY')
            if not api_key:
                self.logger.error("GOOGLE_API_KEY environment variable not set")
                return
            
            genai.configure(api_key=api_key)
            self.embedding_model = genai
            self.embedding_provider = 'gemini'
            self.logger.info(f"Initialized Gemini embedding model: {model_name}")
            
        except Exception as e:
            self.logger.warning(f"Failed to initialize Gemini embedding model: {e}")
    
    def _init_sentence_transformer_embeddings(self, model_name: str):
        """Initialize sentence-transformers embedding model."""
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            self.logger.warning("sentence-transformers package not available")
            return
        
        try:
            self.embedding_model = SentenceTransformer(model_name)
            self.embedding_provider = 'sentence_transformers'
            self.logger.info(f"Initialized sentence-transformers model: {model_name}")
        except Exception as e:
            self.logger.warning(f"Failed to load sentence-transformers model: {e}")
    
    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate embedding vector for text using configured embedding provider.
        
        Args:
            text: Text to generate embedding for
            
        Returns:
            List of floats representing the embedding vector, or None if unavailable
        """
        if not self.embedding_model:
            return None
            
        try:
            if self.embedding_provider == 'gemini':
                # Use Gemini API for embeddings
                result = self.embedding_model.embed_content(
                    model=self.embedding_model_name,
                    content=text,
                    task_type="retrieval_document"
                )
                return result['embedding']
            
            elif self.embedding_provider == 'sentence_transformers':
                # Use sentence-transformers
                embedding = self.embedding_model.encode(text)
                return embedding.tolist()
            
            else:
                self.logger.warning(f"Unknown embedding provider: {self.embedding_provider}")
                return None
                
        except Exception as e:
            self.logger.warning(f"Error generating embedding with {self.embedding_provider}: {e}")
            return None
    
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
            'exec_function_markers': {},
            'embeddings': {}
        }
        
        # Extract full text for analysis
        full_text = conversation.get('full_text', '')
        if not full_text and 'messages' in conversation:
            full_text = ' '.join([msg.get('text', '') for msg in conversation['messages']])
        
        if not full_text:
            self.logger.warning("No text content found in conversation " + results['id'])
            return results
            
        # Generate embeddings for the full conversation
        full_text_embedding = self.generate_embedding(full_text)
        if full_text_embedding:
            results['embeddings']['full_text'] = full_text_embedding
            
        # Generate embeddings for individual messages
        if 'messages' in conversation:
            message_embeddings = []
            for msg in conversation['messages']:
                text = msg.get('text', '')
                if text:
                    embedding = self.generate_embedding(text)
                    if embedding:
                        message_embeddings.append({
                            'message_id': msg.get('id'),
                            'embedding': embedding
                        })
            results['embeddings']['messages'] = message_embeddings
        
        # Extract topics
        results['topics'] = self.extract_topics(full_text)
        
        # Enhanced sentiment analysis with emotion detection
        results['sentiment'] = self.analyze_sentiment(full_text)
        
        # Find cognitive patterns
        results['cognitive_patterns'] = self.detect_cognitive_patterns(full_text)
        
        # Identify potential special interests with semantic similarity
        results['special_interests'] = self.identify_special_interests(conversation.get('messages', []))
        
        # Find executive function markers
        results['exec_function_markers'] = self.detect_executive_function_markers(full_text)
        
        return results
    
    def extract_topics(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract main topics from text with embedding support.
        
        Args:
            text: Text to analyze
            
        Returns:
            List of dictionaries containing topic information
        """
        topics = []
        
        if SENTENCE_TRANSFORMERS_AVAILABLE and self.embedding_model:
            # Split text into sentences
            sentences = sent_tokenize(text) if NLTK_AVAILABLE else text.split('.')
            
            # Generate embeddings for each sentence
            embeddings = []
            for sentence in sentences:
                if len(sentence.strip()) > 0:
                    embedding = self.generate_embedding(sentence)
                    if embedding:
                        embeddings.append(embedding)
            
            if embeddings and SKLEARN_AVAILABLE:
                # Cluster sentences using DBSCAN
                clustering = DBSCAN(eps=0.3, min_samples=2)
                clusters = clustering.fit_predict(embeddings)
                
                # Extract topics from each cluster
                for cluster_id in set(clusters):
                    if cluster_id == -1:  # Skip noise points
                        continue
                        
                    # Get sentences in this cluster
                    cluster_sentences = [s for i, s in enumerate(sentences) if clusters[i] == cluster_id]
                    
                    # Use TF-IDF to find key terms in the cluster
                    vectorizer = TfidfVectorizer(max_features=5)
                    try:
                        tfidf_matrix = vectorizer.fit_transform(cluster_sentences)
                        feature_names = vectorizer.get_feature_names_out()
                        
                        # Get top terms
                        importance = np.asarray(tfidf_matrix.sum(axis=0)).ravel()
                        top_term_indices = importance.argsort()[-5:][::-1]
                        top_terms = [feature_names[i] for i in top_term_indices]
                        
                        topics.append({
                            'terms': top_terms,
                            'sentences': cluster_sentences,
                            'embedding': np.mean(embeddings, axis=0).tolist()
                        })
                    except Exception as e:
                        self.logger.warning("Error extracting topics from cluster: " + str(e))
        
        # Fallback to basic topic extraction if no topics found
        if not topics:
            # Clean and tokenize text
            clean_text = re.sub(r'[^\w\s]', '', text.lower())
            words = clean_text.split()
            
            if NLTK_AVAILABLE:
                # Use NLTK for better tokenization and stopword removal
                try:
                    words = word_tokenize(text.lower())
                    stop_words = set(stopwords.words('english'))
                    words = [w for w in words if w.isalnum() and w not in stop_words]
                except Exception as e:
                    self.logger.warning("Error in NLTK processing: " + str(e))
            
            # Get word frequencies
            word_freq = Counter(words)
            
            # Extract top words as topics
            top_words = word_freq.most_common(10)
            topics = [{
                'terms': [word],
                'count': count,
                'embedding': self.generate_embedding(word) if self.embedding_model else None
            } for word, count in top_words]
        
        return topics
        
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Perform sentiment analysis with emotion detection and intensity scoring.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with sentiment metrics and emotion scores
        """
        # Define emotion lexicons with weights
        emotions = {
            'joy': {'happy': 1.0, 'glad': 0.8, 'excited': 0.9, 'delighted': 1.0, 'pleased': 0.7},
            'interest': {'curious': 0.8, 'fascinated': 1.0, 'intrigued': 0.9, 'engaged': 0.7},
            'anxiety': {'worried': 0.8, 'anxious': 1.0, 'nervous': 0.9, 'uneasy': 0.7},
            'frustration': {'frustrated': 1.0, 'annoyed': 0.8, 'irritated': 0.9, 'upset': 0.7},
            'confusion': {'confused': 1.0, 'unclear': 0.7, 'unsure': 0.8, 'puzzled': 0.9},
            'certainty': {'certain': 1.0, 'sure': 0.8, 'confident': 0.9, 'definite': 1.0}
        }
        
        # Initialize scores
        sentiment_scores = {
            'emotions': {emotion: 0.0 for emotion in emotions},
            'overall_sentiment': 0.0,
            'emotional_intensity': 0.0,
            'sentence_scores': []
        }
        
        # Split into sentences for more granular analysis
        sentences = sent_tokenize(text) if NLTK_AVAILABLE else text.split('.')
        
        for sentence in sentences:
            sentence = sentence.strip().lower()
            if not sentence:
                continue
                
            # Initialize sentence scores
            sentence_scores = {emotion: 0.0 for emotion in emotions}
            
            # Generate sentence embedding if available
            sentence_embedding = None
            if self.embedding_model:
                sentence_embedding = self.generate_embedding(sentence)
            
            # Score each emotion
            for emotion, words in emotions.items():
                for word, weight in words.items():
                    if word in sentence:
                        sentence_scores[emotion] += weight
                        
                        # Boost score if word appears multiple times
                        count = len(re.findall(r'\b' + re.escape(word) + r'\b', sentence))
                        if count > 1:
                            sentence_scores[emotion] += 0.2 * (count - 1)
            
            # Calculate sentence-level metrics
            max_emotion = max(sentence_scores.items(), key=lambda x: x[1])
            sentence_intensity = sum(sentence_scores.values())
            
            # Store sentence-level analysis
            sentiment_scores['sentence_scores'].append({
                'text': sentence,
                'dominant_emotion': max_emotion[0],
                'emotion_scores': sentence_scores,
                'intensity': sentence_intensity,
                'embedding': sentence_embedding
            })
            
            # Update overall scores
            for emotion, score in sentence_scores.items():
                sentiment_scores['emotions'][emotion] += score
        
        # Normalize emotion scores by sentence count
        num_sentences = len(sentiment_scores['sentence_scores'])
        if num_sentences > 0:
            for emotion in sentiment_scores['emotions']:
                sentiment_scores['emotions'][emotion] /= num_sentences
        
        # Calculate overall sentiment (-1 to 1 scale)
        positive_emotions = ['joy', 'interest', 'certainty']
        negative_emotions = ['anxiety', 'frustration', 'confusion']
        
        positive_score = sum(sentiment_scores['emotions'][e] for e in positive_emotions)
        negative_score = sum(sentiment_scores['emotions'][e] for e in negative_emotions)
        
        sentiment_scores['overall_sentiment'] = (positive_score - negative_score) / (positive_score + negative_score + 1e-6)
        sentiment_scores['emotional_intensity'] = (positive_score + negative_score) / len(emotions)
        
        return sentiment_scores
        
    def detect_cognitive_patterns(self, text: str) -> List[Dict[str, Any]]:
        """
        Detect cognitive patterns in text with embedding support.
        
        Args:
            text: Text to analyze
            
        Returns:
            List of dictionaries containing pattern information
        """
        patterns = []
        
        # Split text into sentences
        sentences = sent_tokenize(text) if NLTK_AVAILABLE else text.split('.')
        
        # Patterns to look for (with example indicators)
        pattern_indicators = {
            'detailed_focus': r'\b(specifically|in detail|precisely|exactly)\b',
            'pattern_recognition': r'\b(pattern|similar to|reminds me of|like)\b',
            'systematic_thinking': r'\b(system|process|steps|procedure)\b',
            'abstract_thinking': r'\b(concept|theory|principle|abstract)\b',
            'sensory_references': r'\b(feel|sound|look|taste|smell)\b'
        }
        
        for pattern_type, pattern in pattern_indicators.items():
            matches = []
            for sentence in sentences:
                if re.search(pattern, sentence, re.I):
                    matches.append(sentence)
            
            if matches:
                pattern_info = {
                    'type': pattern_type,
                    'instances': matches,
                    'count': len(matches)
                }
                
                # Generate embedding for the pattern instances
                if self.embedding_model:
                    pattern_text = ' '.join(matches)
                    pattern_info['embedding'] = self.generate_embedding(pattern_text)
                
                patterns.append(pattern_info)
        
        return patterns
    
    def identify_special_interests(self, messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Identify potential special interests with semantic similarity.
        
        Args:
            messages: List of message dictionaries
            
        Returns:
            List of dictionaries containing special interest information
        """
        special_interests = []
        
        # Extract user messages
        user_texts = [msg.get('text', '') for msg in messages if msg.get('role') == 'user']
        if not user_texts:
            return special_interests
            
        # Get topics from all messages
        all_topics = []
        for text in user_texts:
            topics = self.extract_topics(text)
            all_topics.extend(topics)
        
        # Group similar topics using embeddings
        if self.embedding_model:
            topic_groups = {}
            
            for topic in all_topics:
                topic_text = ' '.join(topic['terms'])
                topic_embedding = topic.get('embedding') or self.generate_embedding(topic_text)
                
                if topic_embedding:
                    # Find similar topic group
                    matched_group = None
                    for group_id, group in topic_groups.items():
                        group_embedding = group['embedding']
                        similarity = np.dot(topic_embedding, group_embedding) / (
                            np.linalg.norm(topic_embedding) * np.linalg.norm(group_embedding)
                        )
                        
                        if similarity > 0.8:  # High similarity threshold
                            matched_group = group_id
                            break
                    
                    if matched_group:
                        # Add to existing group
                        group = topic_groups[matched_group]
                        group['terms'].extend(topic['terms'])
                        group['count'] += topic.get('count', 1)
                        group['messages'].append(topic_text)
                    else:
                        # Create new group
                        group_id = len(topic_groups)
                        topic_groups[group_id] = {
                            'terms': topic['terms'],
                            'embedding': topic_embedding,
                            'count': topic.get('count', 1),
                            'messages': [topic_text]
                        }
            
            # Convert groups to special interests
            for group in topic_groups.values():
                if len(group['messages']) >= 2:  # Topic appears in multiple messages
                    special_interests.append({
                        'terms': list(set(group['terms'])),
                        'occurrences': len(group['messages']),
                        'relevance': group['count'],
                        'confidence': min(0.3 + (len(group['messages']) / 10), 0.9),
                        'embedding': group['embedding']
                    })
        else:
            # Fallback to basic frequency-based detection
            for topic in all_topics:
                topic_terms = topic['terms']
                occurrences = sum(1 for text in user_texts if any(term in text.lower() for term in topic_terms))
                
                if occurrences >= 2:
                    special_interests.append({
                        'terms': topic_terms,
                        'occurrences': occurrences,
                        'relevance': topic.get('count', 0),
                        'confidence': min(0.3 + (occurrences / 10), 0.9)
                    })
        
        return special_interests
    
    def detect_executive_function_markers(self, text: str) -> Dict[str, Any]:
        """
        Detect markers related to executive function with semantic understanding.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with executive function metrics
        """
        markers = {
            'planning': {
                'patterns': [
                    r'\b(plan|schedule|organize|arrange|prepare|strategy)\b',
                    r'\b(first|then|next|after|before|finally)\b',
                    r'\b(step[s]?|phase[s]?|stage[s]?)\b'
                ],
                'score': 0.0,
                'examples': []
            },
            'task_management': {
                'patterns': [
                    r'\b(task|todo|to-do|checklist|deadline)\b',
                    r'\b(priority|prioritize|important|urgent)\b',
                    r'\b(complete|finish|done|accomplish)\b'
                ],
                'score': 0.0,
                'examples': []
            },
            'time_awareness': {
                'patterns': [
                    r'\b(time|duration|schedule|when)\b',
                    r'\b(minute[s]?|hour[s]?|day[s]?|week[s]?)\b',
                    r'\b(early|late|on time|delay)\b'
                ],
                'score': 0.0,
                'examples': []
            },
            'working_memory': {
                'patterns': [
                    r'\b(remember|recall|forget|memory)\b',
                    r'\b(keep in mind|note|remind)\b',
                    r'\b(previous|earlier|before|last time)\b'
                ],
                'score': 0.0,
                'examples': []
            },
            'organization': {
                'patterns': [
                    r'\b(organize|structure|system|method)\b',
                    r'\b(folder|file|category|group)\b',
                    r'\b(sort|arrange|order|classify)\b'
                ],
                'score': 0.0,
                'examples': []
            },
            'emotional_regulation': {
                'patterns': [
                    r'\b(feel|emotion|mood|stress)\b',
                    r'\b(overwhelm|anxiety|frustrat|calm)\b',
                    r'\b(cope|handle|manage|deal with)\b'
                ],
                'score': 0.0,
                'examples': []
            }
        }
        
        # Split into sentences for context
        sentences = sent_tokenize(text) if NLTK_AVAILABLE else text.split('.')
        
        # Analyze each sentence
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            # Generate sentence embedding if available
            sentence_embedding = None
            if self.embedding_model:
                sentence_embedding = self.generate_embedding(sentence)
            
            # Check each marker category
            for category, data in markers.items():
                for pattern in data['patterns']:
                    matches = re.finditer(pattern, sentence, re.IGNORECASE)
                    for match in matches:
                        # Increase score
                        markers[category]['score'] += 1.0
                        
                        # Store example with context
                        example = {
                            'text': sentence,
                            'matched_term': match.group(),
                            'embedding': sentence_embedding
                        }
                        markers[category]['examples'].append(example)
        
        # Normalize scores and prepare results
        results = {
            'overall_score': 0.0,
            'categories': {},
            'summary': {
                'strengths': [],
                'challenges': []
            }
        }
        
        # Process each category
        max_score = max(data['score'] for data in markers.values()) or 1.0
        for category, data in markers.items():
            # Normalize score to 0-1 range
            normalized_score = data['score'] / max_score
            
            # Store category results
            results['categories'][category] = {
                'score': normalized_score,
                'examples': data['examples'][:3]  # Store top 3 examples
            }
            
            # Update overall score
            results['overall_score'] += normalized_score
            
            # Identify strengths and challenges
            if normalized_score > 0.7:
                results['summary']['strengths'].append(category)
            elif normalized_score < 0.3 and data['score'] > 0:
                results['summary']['challenges'].append(category)
        
        # Normalize overall score
        results['overall_score'] /= len(markers)
        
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
                cursor.execute("SELECT id FROM topics WHERE name = ?", (topic['terms'][0],))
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
                    """, (topic['terms'][0],))
                    topic_id = cursor.lastrowid
                
                # Link topic to conversation
                cursor.execute("""
                    INSERT OR REPLACE INTO conversation_topics 
                    (conversation_id, topic_id, relevance_score)
                    VALUES (?, ?, ?)
                """, (conversation_id, topic_id, topic.get('count', 0.5)))
            
            # Save special interests
            for interest in analysis_results.get('special_interests', []):
                # Check if topic exists
                cursor.execute("SELECT id FROM topics WHERE name = ?", (interest['terms'][0],))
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
                    """, (interest['terms'][0], interest.get('occurrences', 1)))
            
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
            self.logger.error("Error saving analysis results to database: " + str(e))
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
        print("Error loading conversation data: " + str(e))
        return 1
    
    # Create pipeline and analyze conversation
    pipeline = SimplifiedNLPPipeline(args.db, log_level=log_level)
    results = pipeline.analyze_conversation(conversation)
    
    # Print results
    print(json.dumps(results, indent=2))
    
    # Save to database if specified
    if args.db and 'id' in conversation:
        if pipeline.save_to_database(conversation['id'], results):
            print("Analysis results saved to database: " + args.db)
        else:
            print("Failed to save analysis results to database")
    
    return 0


if __name__ == "__main__":
    main()
