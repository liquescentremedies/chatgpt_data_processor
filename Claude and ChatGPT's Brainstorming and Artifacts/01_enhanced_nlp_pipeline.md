# Enhanced NLP Pipeline with Embedding Support

This file contains the code for the enhanced NLP pipeline with embedding support, extracted from the brainstorming files.

## SimplifiedNLPPipeline Class with Embedding Support

```python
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
import json
from typing import List, Dict, Any, Optional, Tuple
from collections import Counter
import sqlite3

# Core dependencies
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

# Advanced dependencies for embedding and clustering
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.cluster import KMeans, DBSCAN
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False


class SimplifiedNLPPipeline:
    """An enhanced NLP pipeline for ChatGPT conversation analysis with embedding support."""
    
    def __init__(self, db_path: Optional[str] = None, embedding_model: str = 'all-MiniLM-L6-v2', log_level=logging.INFO):
        """
        Initialize the NLP pipeline with embedding support.
        
        Args:
            db_path: Optional path to SQLite database
            embedding_model: Name of the sentence-transformers model to use
            log_level: Logging level
        """
        self.db_path = db_path
        self.embedding_model_name = embedding_model
        self.embedding_model = None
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
        
        # Initialize embedding model if available
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                self.embedding_model = SentenceTransformer(embedding_model)
                self.logger.info(f"Initialized embedding model: {embedding_model}")
            except Exception as e:
                self.logger.warning(f"Failed to initialize embedding model: {e}")
    
    def analyze_conversation(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a conversation and extract insights with embedding-based analysis.
        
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
            'embedding': None,
            'cluster': None
        }
        
        # Extract full text for analysis
        full_text = conversation.get('full_text', '')
        if not full_text and 'messages' in conversation:
            full_text = ' '.join([msg.get('text', '') for msg in conversation['messages']])
        
        if not full_text:
            self.logger.warning(f"No text content found in conversation {results['id']}")
            return results
        
        # Generate embedding for the conversation
        results['embedding'] = self.generate_embedding(full_text)
        
        # Extract topics with embedding support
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
    
    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate embedding vector for text using sentence-transformers.
        
        Args:
            text: Text to generate embedding for
            
        Returns:
            Embedding vector as list of floats, or None if embedding failed
        """
        if not SENTENCE_TRANSFORMERS_AVAILABLE or self.embedding_model is None:
            self.logger.warning("Embedding generation not available")
            return None
        
        try:
            # Truncate text if too long (most models have a token limit)
            max_length = 512  # Approximate token limit for many models
            words = text.split()
            if len(words) > max_length:
                text = ' '.join(words[:max_length])
                self.logger.info(f"Text truncated to {max_length} words for embedding")
            
            # Generate embedding
            embedding = self.embedding_model.encode(text)
            return embedding.tolist()
        except Exception as e:
            self.logger.warning(f"Failed to generate embedding: {e}")
            return None
    
    def cluster_conversations(self, conversations: List[Dict[str, Any]], n_clusters: int = 5) -> List[int]:
        """
        Cluster conversations based on their embeddings.
        
        Args:
            conversations: List of conversation dictionaries with embeddings
            n_clusters: Number of clusters to create
            
        Returns:
            List of cluster assignments (integers) for each conversation
        """
        if not SKLEARN_AVAILABLE or not NUMPY_AVAILABLE:
            self.logger.warning("Clustering not available")
            return [-1] * len(conversations)
        
        # Extract embeddings
        embeddings = []
        valid_indices = []
        for i, conv in enumerate(conversations):
            embedding = conv.get('embedding') or conv.get('analysis', {}).get('embedding')
            if embedding is not None:
                embeddings.append(embedding)
                valid_indices.append(i)
        
        if not embeddings:
            self.logger.warning("No valid embeddings found for clustering")
            return [-1] * len(conversations)
        
        try:
            # Convert to numpy array
            embeddings_array = np.array(embeddings)
            
            # Apply K-means clustering
            kmeans = KMeans(n_clusters=min(n_clusters, len(embeddings)), random_state=42)
            cluster_assignments = kmeans.fit_predict(embeddings_array)
            
            # Map cluster assignments back to original conversations
            results = [-1] * len(conversations)
            for i, cluster in zip(valid_indices, cluster_assignments):
                results[i] = int(cluster)
            
            return results
        except Exception as e:
            self.logger.warning(f"Clustering failed: {e}")
            return [-1] * len(conversations)
    
    def calculate_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """
        Calculate cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Similarity score between 0 and 1
        """
        if not SKLEARN_AVAILABLE or not NUMPY_AVAILABLE:
            self.logger.warning("Similarity calculation not available")
            return 0.0
        
        try:
            # Convert to numpy arrays
            vec1 = np.array(embedding1).reshape(1, -1)
            vec2 = np.array(embedding2).reshape(1, -1)
            
            # Calculate cosine similarity
            sim = cosine_similarity(vec1, vec2)[0][0]
            return float(sim)
        except Exception as e:
            self.logger.warning(f"Similarity calculation failed: {e}")
            return 0.0
    
    def extract_topics(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract main topics from text with embedding support.
        
        Args:
            text: Text to analyze
            
        Returns:
            List of topic dictionaries with name and relevance
        """
        topics = []
        
        # Try embedding-based topic extraction if available
        if SENTENCE_TRANSFORMERS_AVAILABLE and self.embedding_model is not None and SKLEARN_AVAILABLE:
            try:
                # Split text into sentences or chunks
                sentences = sent_tokenize(text) if NLTK_AVAILABLE else text.split('. ')
                if len(sentences) < 3:  # Not enough sentences for clustering
                    self.logger.info("Not enough sentences for embedding-based topic extraction")
                else:
                    # Generate embeddings for each sentence
                    sentence_embeddings = self.embedding_model.encode(sentences)
                    
                    # Cluster sentences
                    n_clusters = min(5, len(sentences) // 2)  # Reasonable number of clusters
                    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
                    clusters = kmeans.fit_predict(sentence_embeddings)
                    
                    # Find central sentences for each cluster
                    central_sentences = []
                    for i in range(n_clusters):
                        cluster_indices = [j for j, c in enumerate(clusters) if c == i]
                        if not cluster_indices:
                            continue
                            
                        # Find sentence closest to cluster center
                        cluster_center = kmeans.cluster_centers_[i]
                        distances = [np.linalg.norm(sentence_embeddings[j] - cluster_center) for j in cluster_indices]
                        central_idx = cluster_indices[np.argmin(distances)]
                        central_sentences.append((sentences[central_idx], len(cluster_indices) / len(sentences)))
                    
                    # Extract keywords from central sentences
                    for sentence, relevance in central_sentences:
                        # Simple keyword extraction
                        words = word_tokenize(sentence) if NLTK_AVAILABLE else sentence.split()
                        stop_words = set(stopwords.words('english')) if NLTK_AVAILABLE else set()
                        keywords = [w.lower() for w in words if w.isalpha() and w.lower() not in stop_words and len(w) > 3]
                        
                        if keywords:
                            # Use most frequent keyword as topic
                            keyword_counts = Counter(keywords)
                            top_keyword = keyword_counts.most_common(1)[0][0]
                            topics.append({
                                'name': top_keyword,
                                'relevance': float(relevance),
                                'example': sentence
                            })
            except Exception as e:
                self.logger.warning(f"Embedding-based topic extraction failed: {e}")
        
        # Fall back to TF-IDF if embedding-based extraction failed or not available
        if not topics and NLTK_AVAILABLE and SKLEARN_AVAILABLE:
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

    # Other methods from the original SimplifiedNLPPipeline class would be included here
    # (analyze_sentiment, detect_cognitive_patterns, identify_special_interests, detect_executive_function_markers, etc.)
```

## Helper Functions for Embedding-Based Analysis

```python
def analyze_conversation_with_embeddings(conversation: Dict[str, Any], db_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Analyze a conversation with embedding support.
    
    Args:
        conversation: Parsed conversation data
        db_path: Optional path to database for saving results
        
    Returns:
        Dictionary with analysis results including embeddings
    """
    pipeline = SimplifiedNLPPipeline(db_path=db_path)
    results = pipeline.analyze_conversation(conversation)
    
    # Save to database if path provided
    if db_path and results:
        pipeline.save_to_database(conversation.get('id', 'unknown'), results)
    
    return results

def cluster_conversations_by_embedding(conversations: List[Dict[str, Any]], n_clusters: int = 5) -> List[Dict[str, Any]]:
    """
    Cluster a list of conversations based on their embeddings.
    
    Args:
        conversations: List of conversation dictionaries
        n_clusters: Number of clusters to create
        
    Returns:
        List of conversations with cluster assignments added
    """
    pipeline = SimplifiedNLPPipeline()
    
    # Generate embeddings for conversations without them
    for conv in conversations:
        if 'embedding' not in conv or conv['embedding'] is None:
            full_text = conv.get('full_text', '')
            if not full_text and 'messages' in conv:
                full_text = ' '.join([msg.get('text', '') for msg in conv['messages']])
            
            if full_text:
                conv['embedding'] = pipeline.generate_embedding(full_text)
    
    # Cluster conversations
    cluster_assignments = pipeline.cluster_conversations(conversations, n_clusters)
    
    # Add cluster assignments to conversations
    for conv, cluster in zip(conversations, cluster_assignments):
        conv['cluster'] = cluster
    
    return conversations

def find_similar_conversations(target_conversation: Dict[str, Any], 
                              all_conversations: List[Dict[str, Any]], 
                              top_n: int = 5) -> List[Tuple[Dict[str, Any], float]]:
    """
    Find conversations most similar to a target conversation.
    
    Args:
        target_conversation: Target conversation to find similar ones to
        all_conversations: List of all conversations to search
        top_n: Number of similar conversations to return
        
    Returns:
        List of tuples (conversation, similarity_score)
    """
    pipeline = SimplifiedNLPPipeline()
    
    # Ensure target has embedding
    target_embedding = target_conversation.get('embedding')
    if target_embedding is None:
        full_text = target_conversation.get('full_text', '')
        if not full_text and 'messages' in target_conversation:
            full_text = ' '.join([msg.get('text', '') for msg in target_conversation['messages']])
        
        if full_text:
            target_embedding = pipeline.generate_embedding(full_text)
    
    if target_embedding is None:
        return []
    
    # Calculate similarities
    similarities = []
    for conv in all_conversations:
        if conv.get('id') == target_conversation.get('id'):
            continue  # Skip the target conversation itself
            
        conv_embedding = conv.get('embedding')
        if conv_embedding is None:
            full_text = conv.get('full_text', '')
            if not full_text and 'messages' in conv:
                full_text = ' '.join([msg.get('text', '') for msg in conv['messages']])
            
            if full_text:
                conv_embedding = pipeline.generate_embedding(full_text)
        
        if conv_embedding is not None:
            similarity = pipeline.calculate_similarity(target_embedding, conv_embedding)
            similarities.append((conv, similarity))
    
    # Sort by similarity and return top N
    similarities.sort(key=lambda x: x[1], reverse=True)
    return similarities[:top_n]
```
