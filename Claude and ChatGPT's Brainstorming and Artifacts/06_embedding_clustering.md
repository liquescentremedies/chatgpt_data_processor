# Embedding and Clustering Tools for ChatGPT Data

This file contains the code for embedding and clustering tools, extracted from the brainstorming files. These tools are designed to generate embeddings and perform clustering on ChatGPT conversation data with a focus on neurodivergent patterns.

## EmbeddingGenerator Class

```python
#!/usr/bin/env python3
"""
Embedding and Clustering Tools for ChatGPT Data Processor

This module provides functionality for generating embeddings and clustering
ChatGPT conversation data, with a focus on identifying neurodivergent-relevant patterns.
"""

import logging
import os
import json
import numpy as np
from typing import List, Dict, Any, Optional, Tuple, Union
import pickle
from datetime import datetime
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans, DBSCAN
from sklearn.manifold import TSNE
from sklearn.decomposition import PCA
import pandas as pd
import seaborn as sns
import umap


class EmbeddingGenerator:
    """Generates embeddings for ChatGPT conversation data."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", cache_dir: str = "embeddings_cache", log_level=logging.INFO):
        """
        Initialize the embedding generator.
        
        Args:
            model_name: Name of the sentence-transformers model to use
            cache_dir: Directory to cache embeddings
            log_level: Logging level
        """
        self.logger = logging.getLogger("embedding_generator")
        self.logger.setLevel(log_level)
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        
        self.model_name = model_name
        self.cache_dir = cache_dir
        
        if not os.path.exists(cache_dir):
            os.makedirs(cache_dir)
        
        # Initialize the model
        self.model = None
        self._load_model()
    
    def _load_model(self) -> None:
        """Load the sentence-transformers model."""
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(self.model_name)
            self.logger.info(f"Loaded model: {self.model_name}")
        except ImportError:
            self.logger.error("sentence-transformers package not found. Please install with: pip install sentence-transformers")
            self.model = None
        except Exception as e:
            self.logger.error(f"Error loading model: {e}")
            self.model = None
    
    def generate_embeddings(self, conversation: Dict[str, Any], force_recompute: bool = False) -> Dict[str, Any]:
        """
        Generate embeddings for a conversation.
        
        Args:
            conversation: Parsed conversation data
            force_recompute: Whether to force recomputation of embeddings
            
        Returns:
            Conversation with added embeddings
        """
        if not self.model:
            self.logger.error("Model not loaded. Cannot generate embeddings.")
            return conversation
        
        try:
            conv_id = conversation.get('id', '')
            if not conv_id:
                self.logger.warning("Conversation has no ID. Using timestamp.")
                conv_id = f"unknown_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            # Check cache
            cache_file = os.path.join(self.cache_dir, f"{conv_id}_embeddings.pkl")
            if os.path.exists(cache_file) and not force_recompute:
                try:
                    with open(cache_file, 'rb') as f:
                        embeddings = pickle.load(f)
                    
                    self.logger.info(f"Loaded embeddings from cache: {cache_file}")
                    
                    # Add embeddings to conversation
                    conversation['embeddings'] = embeddings
                    return conversation
                except Exception as e:
                    self.logger.warning(f"Error loading cached embeddings: {e}")
            
            # Generate embeddings
            embeddings = self._compute_embeddings(conversation)
            
            # Cache embeddings
            try:
                with open(cache_file, 'wb') as f:
                    pickle.dump(embeddings, f)
                self.logger.info(f"Cached embeddings to: {cache_file}")
            except Exception as e:
                self.logger.warning(f"Error caching embeddings: {e}")
            
            # Add embeddings to conversation
            conversation['embeddings'] = embeddings
            return conversation
            
        except Exception as e:
            self.logger.error(f"Error generating embeddings: {e}")
            return conversation
    
    def _compute_embeddings(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """Compute embeddings for different aspects of the conversation."""
        embeddings = {}
        
        try:
            # Get full text
            full_text = conversation.get('full_text', '')
            if full_text:
                embeddings['full_text'] = self.model.encode(full_text).tolist()
            
            # Get messages
            messages = conversation.get('messages', [])
            
            # Generate embeddings for each message
            message_embeddings = []
            for msg in messages:
                text = msg.get('text', '')
                if text:
                    embedding = self.model.encode(text).tolist()
                    message_embeddings.append({
                        'message_id': msg.get('id', ''),
                        'role': msg.get('role', ''),
                        'embedding': embedding
                    })
            
            embeddings['messages'] = message_embeddings
            
            # Generate embeddings for user and assistant messages separately
            user_texts = [msg.get('text', '') for msg in messages if msg.get('role') == 'user' and msg.get('text', '')]
            assistant_texts = [msg.get('text', '') for msg in messages if msg.get('role') == 'assistant' and msg.get('text', '')]
            
            if user_texts:
                # Combine all user messages
                combined_user_text = ' '.join(user_texts)
                embeddings['user_combined'] = self.model.encode(combined_user_text).tolist()
                
                # Individual user messages
                if len(user_texts) > 1:
                    embeddings['user_messages'] = [self.model.encode(text).tolist() for text in user_texts]
            
            if assistant_texts:
                # Combine all assistant messages
                combined_assistant_text = ' '.join(assistant_texts)
                embeddings['assistant_combined'] = self.model.encode(combined_assistant_text).tolist()
                
                # Individual assistant messages
                if len(assistant_texts) > 1:
                    embeddings['assistant_messages'] = [self.model.encode(text).tolist() for text in assistant_texts]
            
            return embeddings
            
        except Exception as e:
            self.logger.error(f"Error computing embeddings: {e}")
            return embeddings
    
    def generate_batch_embeddings(self, conversations: List[Dict[str, Any]], force_recompute: bool = False) -> List[Dict[str, Any]]:
        """
        Generate embeddings for a batch of conversations.
        
        Args:
            conversations: List of parsed conversations
            force_recompute: Whether to force recomputation of embeddings
            
        Returns:
            List of conversations with added embeddings
        """
        if not self.model:
            self.logger.error("Model not loaded. Cannot generate embeddings.")
            return conversations
        
        results = []
        for i, conv in enumerate(conversations):
            self.logger.info(f"Generating embeddings for conversation {i+1}/{len(conversations)}")
            conv_with_embeddings = self.generate_embeddings(conv, force_recompute=force_recompute)
            results.append(conv_with_embeddings)
        
        return results


class ConversationClusterer:
    """Clusters ChatGPT conversations based on embeddings."""
    
    def __init__(self, output_dir: str = "clustering_results", log_level=logging.INFO):
        """
        Initialize the conversation clusterer.
        
        Args:
            output_dir: Directory to save clustering results
            log_level: Logging level
        """
        self.logger = logging.getLogger("conversation_clusterer")
        self.logger.setLevel(log_level)
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Set default style
        plt.style.use('seaborn-v0_8-whitegrid')
        sns.set_palette("muted")
    
    def cluster_conversations(self, conversations: List[Dict[str, Any]], 
                              embedding_type: str = 'full_text',
                              n_clusters: int = 5,
                              algorithm: str = 'kmeans',
                              save_results: bool = True) -> Dict[str, Any]:
        """
        Cluster conversations based on embeddings.
        
        Args:
            conversations: List of conversations with embeddings
            embedding_type: Type of embedding to use ('full_text', 'user_combined', etc.)
            n_clusters: Number of clusters (for KMeans)
            algorithm: Clustering algorithm ('kmeans' or 'dbscan')
            save_results: Whether to save clustering results
            
        Returns:
            Dictionary with clustering results
        """
        try:
            # Extract embeddings
            embedding_data = []
            conversation_ids = []
            titles = []
            
            for conv in conversations:
                embeddings = conv.get('embeddings', {})
                
                if embedding_type in embeddings:
                    embedding = embeddings[embedding_type]
                    
                    if isinstance(embedding, list) and len(embedding) > 0:
                        embedding_data.append(embedding)
                        conversation_ids.append(conv.get('id', ''))
                        titles.append(conv.get('title', 'Untitled'))
            
            if not embedding_data:
                self.logger.error(f"No embeddings found of type: {embedding_type}")
                return {}
            
            # Convert to numpy array
            embedding_array = np.array(embedding_data)
            
            # Perform clustering
            if algorithm == 'kmeans':
                clusters, cluster_centers = self._kmeans_clustering(embedding_array, n_clusters)
            elif algorithm == 'dbscan':
                clusters = self._dbscan_clustering(embedding_array)
                cluster_centers = None
            else:
                self.logger.error(f"Unknown clustering algorithm: {algorithm}")
                return {}
            
            # Create results
            results = {
                'algorithm': algorithm,
                'embedding_type': embedding_type,
                'n_clusters': len(set(clusters)) - (1 if -1 in clusters else 0),
                'conversation_clusters': []
            }
            
            for i, (conv_id, title, cluster) in enumerate(zip(conversation_ids, titles, clusters)):
                results['conversation_clusters'].append({
                    'conversation_id': conv_id,
                    'title': title,
                    'cluster': int(cluster)
                })
            
            # Generate visualization
            if save_results:
                self._visualize_clusters(embedding_array, clusters, titles, algorithm, embedding_type)
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error clustering conversations: {e}")
            return {}
    
    def _kmeans_clustering(self, embeddings: np.ndarray, n_clusters: int) -> Tuple[np.ndarray, np.ndarray]:
        """Perform KMeans clustering."""
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        clusters = kmeans.fit_predict(embeddings)
        return clusters, kmeans.cluster_centers_
    
    def _dbscan_clustering(self, embeddings: np.ndarray) -> np.ndarray:
        """Perform DBSCAN clustering."""
        dbscan = DBSCAN(eps=0.5, min_samples=2)
        clusters = dbscan.fit_predict(embeddings)
        return clusters
    
    def _visualize_clusters(self, embeddings: np.ndarray, clusters: np.ndarray, 
                           titles: List[str], algorithm: str, embedding_type: str) -> None:
        """Visualize clustering results."""
        try:
            # Reduce dimensionality for visualization
            if embeddings.shape[1] > 2:
                # Try UMAP first (better for visualization)
                try:
                    reducer = umap.UMAP(random_state=42)
                    embedding_2d = reducer.fit_transform(embeddings)
                    dim_reduction = "UMAP"
                except:
                    # Fall back to t-SNE
                    try:
                        tsne = TSNE(n_components=2, random_state=42)
                        embedding_2d = tsne.fit_transform(embeddings)
                        dim_reduction = "t-SNE"
                    except:
                        # Fall back to PCA
                        pca = PCA(n_components=2, random_state=42)
                        embedding_2d = pca.fit_transform(embeddings)
                        dim_reduction = "PCA"
            else:
                embedding_2d = embeddings
                dim_reduction = "Original"
            
            # Create figure
            plt.figure(figsize=(12, 8))
            
            # Create a scatter plot
            scatter = plt.scatter(embedding_2d[:, 0], embedding_2d[:, 1], 
                                 c=clusters, cmap='viridis', alpha=0.8, s=100)
            
            # Add labels for each point
            for i, title in enumerate(titles):
                # Truncate long titles
                if len(title) > 20:
                    title = title[:17] + '...'
                plt.annotate(title, (embedding_2d[i, 0], embedding_2d[i, 1]), 
                             fontsize=8, alpha=0.7)
            
            # Add a legend
            legend1 = plt.legend(*scatter.legend_elements(),
                                title="Clusters")
            plt.gca().add_artist(legend1)
            
            # Add title and labels
            plt.title(f"Conversation Clustering ({algorithm.upper()}) - {embedding_type}")
            plt.xlabel(f"Dimension 1 ({dim_reduction})")
            plt.ylabel(f"Dimension 2 ({dim_reduction})")
            
            # Save figure
            filename = os.path.join(self.output_dir, f"clusters_{algorithm}_{embedding_type}.png")
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            plt.close()
            
            self.logger.info(f"Saved clustering visualization to: {filename}")
            
        except Exception as e:
            self.logger.error(f"Error visualizing clusters: {e}")
    
    def find_similar_conversations(self, target_conversation: Dict[str, Any], 
                                  conversations: List[Dict[str, Any]],
                                  embedding_type: str = 'full_text',
                                  n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Find conversations similar to a target conversation.
        
        Args:
            target_conversation: Target conversation with embeddings
            conversations: List of conversations with embeddings
            embedding_type: Type of embedding to use
            n_results: Number of similar conversations to return
            
        Returns:
            List of similar conversations with similarity scores
        """
        try:
            # Get target embedding
            target_embeddings = target_conversation.get('embeddings', {})
            
            if embedding_type not in target_embeddings:
                self.logger.error(f"Target conversation has no embedding of type: {embedding_type}")
                return []
            
            target_embedding = np.array(target_embeddings[embedding_type])
            
            # Calculate similarities
            similarities = []
            
            for conv in conversations:
                # Skip the target conversation itself
                if conv.get('id', '') == target_conversation.get('id', ''):
                    continue
                
                embeddings = conv.get('embeddings', {})
                
                if embedding_type in embeddings:
                    embedding = np.array(embeddings[embedding_type])
                    
                    # Calculate cosine similarity
                    similarity = self._cosine_similarity(target_embedding, embedding)
                    
                    similarities.append({
                        'conversation_id': conv.get('id', ''),
                        'title': conv.get('title', 'Untitled'),
                        'similarity': similarity
                    })
            
            # Sort by similarity (descending)
            similarities.sort(key=lambda x: x['similarity'], reverse=True)
            
            # Return top n results
            return similarities[:n_results]
            
        except Exception as e:
            self.logger.error(f"Error finding similar conversations: {e}")
            return []
    
    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors."""
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
    
    def cluster_messages(self, conversation: Dict[str, Any], 
                         n_clusters: int = 3,
                         save_results: bool = True) -> Dict[str, Any]:
        """
        Cluster messages within a single conversation.
        
        Args:
            conversation: Conversation with message embeddings
            n_clusters: Number of clusters
            save_results: Whether to save clustering results
            
        Returns:
            Dictionary with clustering results
        """
        try:
            # Extract message embeddings
            embeddings = conversation.get('embeddings', {})
            message_embeddings = embeddings.get('messages', [])
            
            if not message_embeddings:
                self.logger.error("No message embeddings found")
                return {}
            
            # Extract data
            embedding_data = []
            message_ids = []
            roles = []
            texts = []
            
            for msg in message_embeddings:
                embedding = msg.get('embedding', [])
                
                if embedding:
                    embedding_data.append(embedding)
                    message_ids.append(msg.get('message_id', ''))
                    roles.append(msg.get('role', ''))
                    
                    # Find original message text
                    for orig_msg in conversation.get('messages', []):
                        if orig_msg.get('id', '') == msg.get('message_id', ''):
                            # Truncate text for display
                            text = orig_msg.get('text', '')
                            if len(text) > 50:
                                text = text[:47] + '...'
                            texts.append(text)
                            break
                    else:
                        texts.append('')
            
            if not embedding_data:
                self.logger.error("No valid message embeddings found")
                return {}
            
            # Convert to numpy array
            embedding_array = np.array(embedding_data)
            
            # Perform clustering
            kmeans = KMeans(n_clusters=min(n_clusters, len(embedding_data)), random_state=42)
            clusters = kmeans.fit_predict(embedding_array)
            
            # Create results
            results = {
                'conversation_id': conversation.get('id', ''),
                'title': conversation.get('title', 'Untitled'),
                'n_clusters': len(set(clusters)),
                'message_clusters': []
            }
            
            for i, (msg_id, role, text, cluster) in enumerate(zip(message_ids, roles, texts, clusters)):
                results['message_clusters'].append({
                    'message_id': msg_id,
                    'role': role,
                    'text': text,
                    'cluster': int(cluster)
                })
            
            # Generate visualization
            if save_results:
                self._visualize_message_clusters(conversation, embedding_array, clusters, texts, roles)
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error clustering messages: {e}")
            return {}
    
    def _visualize_message_clusters(self, conversation: Dict[str, Any], 
                                   embeddings: np.ndarray, clusters: np.ndarray,
                                   texts: List[str], roles: List[str]) -> None:
        """Visualize message clustering results."""
        try:
            # Reduce dimensionality for visualization
            if embeddings.shape[1] > 2:
                # Try UMAP first
                try:
                    reducer = umap.UMAP(random_state=42)
                    embedding_2d = reducer.fit_transform(embeddings)
                    dim_reduction = "UMAP"
                except:
                    # Fall back to t-SNE
                    try:
                        tsne = TSNE(n_components=2, random_state=42)
                        embedding_2d = tsne.fit_transform(embeddings)
                        dim_reduction = "t-SNE"
                    except:
                        # Fall back to PCA
                        pca = PCA(n_components=2, random_state=42)
                        embedding_2d = pca.fit_transform(embeddings)
                        dim_reduction = "PCA"
            else:
                embedding_2d = embeddings
                dim_reduction = "Original"
            
            # Create figure
            plt.figure(figsize=(12, 8))
            
            # Create a color map for roles
            role_colors = {'user': 'blue', 'assistant': 'green'}
            colors = [role_colors.get(role, 'gray') for role in roles]
            
            # Create a scatter plot with role colors and cluster markers
            for i, (x, y, color, cluster) in enumerate(zip(embedding_2d[:, 0], embedding_2d[:, 1], colors, clusters)):
                plt.scatter(x, y, c=color, marker=f"${cluster}$", s=150, alpha=0.8)
                
                # Add text labels
                if texts[i]:
                    plt.annotate(texts[i], (x, y), fontsize=8, alpha=0.7)
            
            # Add a legend for roles
            role_patches = [plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=color, markersize=10, label=role)
                           for role, color in role_colors.items()]
            plt.legend(handles=role_patches, title="Roles")
            
            # Add title and labels
            conv_title = conversation.get('title', 'Untitled')
            if len(conv_title) > 30:
                conv_title = conv_title[:27] + '...'
                
            plt.title(f"Message Clustering - {conv_title}")
            plt.xlabel(f"Dimension 1 ({dim_reduction})")
            plt.ylabel(f"Dimension 2 ({dim_reduction})")
            
            # Save figure
            conv_id = conversation.get('id', 'unknown')
            filename = os.path.join(self.output_dir, f"message_clusters_{conv_id}.png")
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            plt.close()
            
            self.logger.info(f"Saved message clustering visualization to: {filename}")
            
        except Exception as e:
            self.logger.error(f"Error visualizing message clusters: {e}")
```

## Helper Functions for Embedding and Clustering

```python
def generate_embeddings(conversation: Dict[str, Any], model_name: str = "all-MiniLM-L6-v2") -> Dict[str, Any]:
    """
    Generate embeddings for a single conversation.
    
    Args:
        conversation: Parsed conversation data
        model_name: Name of the sentence-transformers model to use
        
    Returns:
        Conversation with added embeddings
    """
    generator = EmbeddingGenerator(model_name=model_name)
    return generator.generate_embeddings(conversation)

def generate_batch_embeddings(conversations: List[Dict[str, Any]], model_name: str = "all-MiniLM-L6-v2") -> List[Dict[str, Any]]:
    """
    Generate embeddings for a batch of conversations.
    
    Args:
        conversations: List of parsed conversations
        model_name: Name of the sentence-transformers model to use
        
    Returns:
        List of conversations with added embeddings
    """
    generator = EmbeddingGenerator(model_name=model_name)
    return generator.generate_batch_embeddings(conversations)

def cluster_conversations(conversations: List[Dict[str, Any]], n_clusters: int = 5) -> Dict[str, Any]:
    """
    Cluster conversations based on embeddings.
    
    Args:
        conversations: List of conversations with embeddings
        n_clusters: Number of clusters
        
    Returns:
        Dictionary with clustering results
    """
    clusterer = ConversationClusterer()
    return clusterer.cluster_conversations(conversations, n_clusters=n_clusters)

def find_similar_conversations(target_conversation: Dict[str, Any], conversations: List[Dict[str, Any]], n_results: int = 5) -> List[Dict[str, Any]]:
    """
    Find conversations similar to a target conversation.
    
    Args:
        target_conversation: Target conversation with embeddings
        conversations: List of conversations with embeddings
        n_results: Number of similar conversations to return
        
    Returns:
        List of similar conversations with similarity scores
    """
    clusterer = ConversationClusterer()
    return clusterer.find_similar_conversations(target_conversation, conversations, n_results=n_results)

def cluster_messages(conversation: Dict[str, Any], n_clusters: int = 3) -> Dict[str, Any]:
    """
    Cluster messages within a single conversation.
    
    Args:
        conversation: Conversation with message embeddings
        n_clusters: Number of clusters
        
    Returns:
        Dictionary with clustering results
    """
    clusterer = ConversationClusterer()
    return clusterer.cluster_messages(conversation, n_clusters=n_clusters)

def process_conversations_with_embeddings(conversations: List[Dict[str, Any]], 
                                         model_name: str = "all-MiniLM-L6-v2",
                                         perform_clustering: bool = True,
                                         n_clusters: int = 5) -> Dict[str, Any]:
    """
    Process a batch of conversations with embeddings and clustering.
    
    Args:
        conversations: List of parsed conversations
        model_name: Name of the sentence-transformers model to use
        perform_clustering: Whether to perform clustering
        n_clusters: Number of clusters
        
    Returns:
        Dictionary with processing results
    """
    # Generate embeddings
    generator = EmbeddingGenerator(model_name=model_name)
    conversations_with_embeddings = generator.generate_batch_embeddings(conversations)
    
    results = {
        'conversations_with_embeddings': conversations_with_embeddings,
        'clustering_results': None
    }
    
    # Perform clustering if requested
    if perform_clustering and len(conversations) > 1:
        clusterer = ConversationClusterer()
        clustering_results = clusterer.cluster_conversations(conversations_with_embeddings, n_clusters=n_clusters)
        results['clustering_results'] = clustering_results
    
    return results
```
