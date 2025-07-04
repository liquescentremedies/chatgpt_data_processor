# Visualization Tools for ChatGPT Data

This file contains the code for visualization tools, extracted from the brainstorming files. These tools are designed to create insightful visualizations of ChatGPT conversation data with a focus on neurodivergent patterns.

## DataVisualizer Class

```python
#!/usr/bin/env python3
"""
Visualization Tools for ChatGPT Data Processor

This module provides visualization capabilities for ChatGPT conversation data,
with a focus on neurodivergent-relevant patterns and insights.
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
import os
import json
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.figure import Figure
import numpy as np
from datetime import datetime
import seaborn as sns
from wordcloud import WordCloud
import pandas as pd


class DataVisualizer:
    """Creates visualizations for ChatGPT conversation data with neurodivergent focus."""
    
    def __init__(self, output_dir: str = "visualizations", log_level=logging.INFO):
        """
        Initialize the data visualizer.
        
        Args:
            output_dir: Directory to save visualization outputs
            log_level: Logging level
        """
        self.logger = logging.getLogger("data_visualizer")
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
        
        # Custom color scheme for neurodivergent-friendly visualizations
        self.colors = {
            'primary': '#3498db',  # Blue
            'secondary': '#2ecc71',  # Green
            'accent': '#e74c3c',  # Red
            'neutral': '#95a5a6',  # Gray
            'highlight': '#f39c12',  # Orange
            'background': '#ecf0f1'  # Light Gray
        }
        
        # Set default figure size
        plt.rcParams['figure.figsize'] = (10, 6)
        plt.rcParams['font.size'] = 12
    
    def create_conversation_summary(self, conversation: Dict[str, Any], save: bool = True) -> Optional[Figure]:
        """
        Create a summary visualization for a single conversation.
        
        Args:
            conversation: Parsed conversation data
            save: Whether to save the visualization to file
            
        Returns:
            Matplotlib figure if successful, None otherwise
        """
        if not conversation:
            self.logger.error("Cannot visualize empty conversation")
            return None
        
        try:
            # Create figure with subplots
            fig, axs = plt.subplots(2, 2, figsize=(15, 10))
            fig.suptitle(f"Conversation Summary: {conversation.get('title', 'Untitled')}", fontsize=16)
            
            # Plot 1: Message length distribution
            self._plot_message_lengths(conversation, axs[0, 0])
            
            # Plot 2: Message role distribution
            self._plot_role_distribution(conversation, axs[0, 1])
            
            # Plot 3: Conversation timeline
            self._plot_conversation_timeline(conversation, axs[1, 0])
            
            # Plot 4: Complexity metrics
            self._plot_complexity_metrics(conversation, axs[1, 1])
            
            # Adjust layout
            plt.tight_layout(rect=[0, 0, 1, 0.96])
            
            # Save if requested
            if save:
                conv_id = conversation.get('id', 'unknown')
                filename = os.path.join(self.output_dir, f"conversation_summary_{conv_id}.png")
                plt.savefig(filename, dpi=300, bbox_inches='tight')
                self.logger.info(f"Saved conversation summary to {filename}")
            
            return fig
            
        except Exception as e:
            self.logger.error(f"Error creating conversation summary: {e}")
            return None
    
    def _plot_message_lengths(self, conversation: Dict[str, Any], ax: plt.Axes) -> None:
        """Plot message length distribution."""
        messages = conversation.get('messages', [])
        
        user_lengths = [len(msg.get('text', '').split()) for msg in messages if msg.get('role') == 'user']
        assistant_lengths = [len(msg.get('text', '').split()) for msg in messages if msg.get('role') == 'assistant']
        
        ax.hist(user_lengths, alpha=0.7, label='User', color=self.colors['primary'])
        ax.hist(assistant_lengths, alpha=0.7, label='Assistant', color=self.colors['secondary'])
        
        ax.set_xlabel('Message Length (words)')
        ax.set_ylabel('Frequency')
        ax.set_title('Message Length Distribution')
        ax.legend()
    
    def _plot_role_distribution(self, conversation: Dict[str, Any], ax: plt.Axes) -> None:
        """Plot distribution of message roles."""
        messages = conversation.get('messages', [])
        
        roles = [msg.get('role', '') for msg in messages]
        role_counts = pd.Series(roles).value_counts()
        
        colors = [self.colors['primary'] if role == 'user' else self.colors['secondary'] for role in role_counts.index]
        
        ax.bar(role_counts.index, role_counts.values, color=colors)
        ax.set_xlabel('Role')
        ax.set_ylabel('Count')
        ax.set_title('Message Role Distribution')
        
        # Add count labels
        for i, v in enumerate(role_counts.values):
            ax.text(i, v + 0.1, str(v), ha='center')
    
    def _plot_conversation_timeline(self, conversation: Dict[str, Any], ax: plt.Axes) -> None:
        """Plot conversation timeline with message lengths."""
        messages = conversation.get('messages', [])
        
        try:
            # Extract timestamps and convert to datetime
            timestamps = []
            lengths = []
            roles = []
            
            for msg in messages:
                try:
                    timestamp = datetime.fromisoformat(msg.get('create_time', '').replace('Z', '+00:00'))
                    timestamps.append(timestamp)
                    lengths.append(len(msg.get('text', '').split()))
                    roles.append(msg.get('role', ''))
                except (ValueError, TypeError):
                    continue
            
            if not timestamps:
                ax.text(0.5, 0.5, "No timestamp data available", ha='center', va='center')
                ax.set_title('Conversation Timeline')
                return
            
            # Create colors based on roles
            colors = [self.colors['primary'] if role == 'user' else self.colors['secondary'] for role in roles]
            
            # Plot message lengths over time
            ax.scatter(timestamps, lengths, c=colors, alpha=0.7, s=50)
            
            # Connect points with lines
            ax.plot(timestamps, lengths, color=self.colors['neutral'], alpha=0.3)
            
            # Format x-axis as dates
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
            
            ax.set_xlabel('Time')
            ax.set_ylabel('Message Length (words)')
            ax.set_title('Conversation Timeline')
            
            # Add legend
            user_patch = plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=self.colors['primary'], markersize=10, label='User')
            assistant_patch = plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=self.colors['secondary'], markersize=10, label='Assistant')
            ax.legend(handles=[user_patch, assistant_patch])
            
        except Exception as e:
            self.logger.warning(f"Error plotting conversation timeline: {e}")
            ax.text(0.5, 0.5, "Error creating timeline", ha='center', va='center')
            ax.set_title('Conversation Timeline')
    
    def _plot_complexity_metrics(self, conversation: Dict[str, Any], ax: plt.Axes) -> None:
        """Plot complexity metrics."""
        try:
            # Extract complexity metrics if available
            metadata = conversation.get('metadata', {})
            complexity = metadata.get('complexity_metrics', {})
            
            if not complexity:
                # Calculate basic complexity metrics
                full_text = conversation.get('full_text', '')
                sentences = full_text.split('.')
                words = full_text.split()
                
                avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences) if sentences else 0
                avg_word_length = sum(len(w) for w in words) / len(words) if words else 0
                unique_words = len(set(w.lower() for w in words))
                vocabulary_richness = unique_words / len(words) if words else 0
                
                complexity = {
                    'avg_sentence_length': avg_sentence_length,
                    'avg_word_length': avg_word_length,
                    'vocabulary_richness': vocabulary_richness,
                    'code_blocks_count': full_text.count('```'),
                    'list_items_count': sum(1 for line in full_text.split('\n') if line.strip().startswith(('-', '*', '1.'))),
                    'question_count': full_text.count('?')
                }
            
            # Create metrics for visualization
            metrics = {
                'Avg Sentence Length': complexity.get('avg_sentence_length', 0),
                'Avg Word Length': complexity.get('avg_word_length', 0),
                'Vocabulary Richness': complexity.get('vocabulary_richness', 0) * 10,  # Scale for visibility
                'Code Blocks': complexity.get('code_blocks_count', 0),
                'List Items': complexity.get('list_items_count', 0) / 10 if complexity.get('list_items_count', 0) > 10 else complexity.get('list_items_count', 0),  # Scale for visibility
                'Questions': complexity.get('question_count', 0)
            }
            
            # Create radar chart
            categories = list(metrics.keys())
            values = list(metrics.values())
            
            # Close the plot
            values.append(values[0])
            categories.append(categories[0])
            
            # Calculate angle for each category
            angles = np.linspace(0, 2*np.pi, len(categories), endpoint=False).tolist()
            angles += angles[:1]  # Close the loop
            
            # Plot
            ax.plot(angles, values, color=self.colors['primary'], linewidth=2)
            ax.fill(angles, values, color=self.colors['primary'], alpha=0.25)
            
            # Set category labels
            ax.set_xticks(angles[:-1])
            ax.set_xticklabels(categories[:-1])
            
            # Remove y-axis labels
            ax.set_yticklabels([])
            
            ax.set_title('Complexity Metrics')
            
        except Exception as e:
            self.logger.warning(f"Error plotting complexity metrics: {e}")
            ax.text(0.5, 0.5, "Error creating complexity metrics", ha='center', va='center')
            ax.set_title('Complexity Metrics')
    
    def create_wordcloud(self, conversation: Dict[str, Any], role: Optional[str] = None, save: bool = True) -> Optional[Figure]:
        """
        Create a word cloud visualization for conversation text.
        
        Args:
            conversation: Parsed conversation data
            role: Filter by role ('user' or 'assistant'), or None for all text
            save: Whether to save the visualization to file
            
        Returns:
            Matplotlib figure if successful, None otherwise
        """
        if not conversation:
            self.logger.error("Cannot create wordcloud for empty conversation")
            return None
        
        try:
            # Extract text based on role filter
            messages = conversation.get('messages', [])
            
            if role:
                text = ' '.join([msg.get('text', '') for msg in messages if msg.get('role') == role])
                role_label = role.capitalize()
            else:
                text = ' '.join([msg.get('text', '') for msg in messages])
                role_label = 'All'
            
            if not text:
                self.logger.warning(f"No text found for role: {role}")
                return None
            
            # Create wordcloud
            wordcloud = WordCloud(
                width=800, 
                height=400, 
                background_color=self.colors['background'],
                colormap='viridis',
                max_words=100,
                contour_width=1,
                contour_color='steelblue'
            ).generate(text)
            
            # Create figure
            fig, ax = plt.subplots(figsize=(12, 8))
            ax.imshow(wordcloud, interpolation='bilinear')
            ax.axis('off')
            
            title = f"Word Cloud - {role_label} Messages"
            ax.set_title(title, fontsize=16)
            
            # Save if requested
            if save:
                conv_id = conversation.get('id', 'unknown')
                role_suffix = f"_{role}" if role else ""
                filename = os.path.join(self.output_dir, f"wordcloud{role_suffix}_{conv_id}.png")
                plt.savefig(filename, dpi=300, bbox_inches='tight')
                self.logger.info(f"Saved wordcloud to {filename}")
            
            return fig
            
        except Exception as e:
            self.logger.error(f"Error creating wordcloud: {e}")
            return None
    
    def create_cognitive_profile(self, conversation: Dict[str, Any], save: bool = True) -> Optional[Figure]:
        """
        Create a cognitive profile visualization.
        
        Args:
            conversation: Parsed conversation data
            save: Whether to save the visualization to file
            
        Returns:
            Matplotlib figure if successful, None otherwise
        """
        if not conversation:
            self.logger.error("Cannot create cognitive profile for empty conversation")
            return None
        
        try:
            # Extract cognitive markers if available
            metadata = conversation.get('metadata', {})
            cognitive_markers = metadata.get('cognitive_markers', {})
            emotional_markers = metadata.get('emotional_markers', {})
            executive_function = metadata.get('executive_function', {})
            
            if not cognitive_markers and not emotional_markers and not executive_function:
                self.logger.warning("No cognitive profile data available")
                return None
            
            # Create figure with subplots
            fig, axs = plt.subplots(1, 3, figsize=(18, 6))
            fig.suptitle(f"Cognitive Profile: {conversation.get('title', 'Untitled')}", fontsize=16)
            
            # Plot cognitive markers
            self._plot_radar(axs[0], cognitive_markers, "Cognitive Patterns", self.colors['primary'])
            
            # Plot emotional markers
            self._plot_radar(axs[1], emotional_markers, "Emotional Patterns", self.colors['secondary'])
            
            # Plot executive function markers
            self._plot_radar(axs[2], executive_function, "Executive Function", self.colors['highlight'])
            
            # Adjust layout
            plt.tight_layout(rect=[0, 0, 1, 0.96])
            
            # Save if requested
            if save:
                conv_id = conversation.get('id', 'unknown')
                filename = os.path.join(self.output_dir, f"cognitive_profile_{conv_id}.png")
                plt.savefig(filename, dpi=300, bbox_inches='tight')
                self.logger.info(f"Saved cognitive profile to {filename}")
            
            return fig
            
        except Exception as e:
            self.logger.error(f"Error creating cognitive profile: {e}")
            return None
    
    def _plot_radar(self, ax: plt.Axes, data: Dict[str, Any], title: str, color: str) -> None:
        """Helper function to plot radar charts."""
        try:
            if not data:
                ax.text(0.5, 0.5, "No data available", ha='center', va='center')
                ax.set_title(title)
                return
            
            # Filter out composite scores (those with '_score' suffix)
            filtered_data = {k: v for k, v in data.items() if not k.endswith('_score')}
            
            # Create radar chart
            categories = list(filtered_data.keys())
            values = list(filtered_data.values())
            
            # Ensure values are numeric
            values = [float(v) if v is not None else 0 for v in values]
            
            # Close the plot
            values.append(values[0])
            categories.append(categories[0])
            
            # Calculate angle for each category
            angles = np.linspace(0, 2*np.pi, len(categories), endpoint=False).tolist()
            angles += angles[:1]  # Close the loop
            
            # Plot
            ax.plot(angles, values, color=color, linewidth=2)
            ax.fill(angles, values, color=color, alpha=0.25)
            
            # Set category labels
            ax.set_xticks(angles[:-1])
            ax.set_xticklabels([c.replace('_', ' ').title() for c in categories[:-1]], fontsize=8)
            
            # Remove y-axis labels
            ax.set_yticklabels([])
            
            ax.set_title(title)
            
        except Exception as e:
            self.logger.warning(f"Error plotting radar chart: {e}")
            ax.text(0.5, 0.5, "Error creating chart", ha='center', va='center')
            ax.set_title(title)
    
    def create_conversation_comparison(self, conversations: List[Dict[str, Any]], metric: str, save: bool = True) -> Optional[Figure]:
        """
        Create a comparison visualization across multiple conversations.
        
        Args:
            conversations: List of parsed conversations
            metric: Metric to compare ('message_count', 'complexity_score', etc.)
            save: Whether to save the visualization to file
            
        Returns:
            Matplotlib figure if successful, None otherwise
        """
        if not conversations:
            self.logger.error("Cannot create comparison with empty conversations list")
            return None
        
        try:
            # Extract data for comparison
            titles = []
            values = []
            
            for conv in conversations:
                # Extract title (truncate if too long)
                title = conv.get('title', 'Untitled')
                if len(title) > 20:
                    title = title[:17] + '...'
                titles.append(title)
                
                # Extract metric value
                if metric == 'message_count':
                    value = len(conv.get('messages', []))
                elif metric == 'word_count':
                    value = len(conv.get('full_text', '').split())
                elif metric.startswith('metadata.'):
                    # Extract from nested metadata
                    parts = metric.split('.')
                    value = conv
                    for part in parts:
                        value = value.get(part, {})
                    value = value if isinstance(value, (int, float)) else 0
                else:
                    # Try to find in top-level keys
                    value = conv.get(metric, 0)
                
                values.append(value)
            
            # Create bar chart
            fig, ax = plt.subplots(figsize=(12, 6))
            
            bars = ax.bar(titles, values, color=self.colors['primary'])
            
            # Add value labels
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{height:.1f}' if isinstance(height, float) else f'{height}',
                        ha='center', va='bottom')
            
            ax.set_xlabel('Conversation')
            ax.set_ylabel(metric.replace('_', ' ').title())
            ax.set_title(f'Comparison by {metric.replace("_", " ").title()}')
            
            # Rotate x-axis labels if many conversations
            if len(conversations) > 5:
                plt.xticks(rotation=45, ha='right')
            
            plt.tight_layout()
            
            # Save if requested
            if save:
                filename = os.path.join(self.output_dir, f"comparison_{metric}.png")
                plt.savefig(filename, dpi=300, bbox_inches='tight')
                self.logger.info(f"Saved comparison to {filename}")
            
            return fig
            
        except Exception as e:
            self.logger.error(f"Error creating comparison: {e}")
            return None
```

## Helper Functions for Visualization

```python
def create_conversation_summary(conversation: Dict[str, Any], output_dir: str = "visualizations") -> str:
    """
    Create a summary visualization for a single conversation.
    
    Args:
        conversation: Parsed conversation data
        output_dir: Directory to save visualization outputs
        
    Returns:
        Path to saved visualization file
    """
    visualizer = DataVisualizer(output_dir=output_dir)
    fig = visualizer.create_conversation_summary(conversation)
    
    if fig:
        conv_id = conversation.get('id', 'unknown')
        return os.path.join(output_dir, f"conversation_summary_{conv_id}.png")
    else:
        return ""

def create_cognitive_profile(conversation: Dict[str, Any], output_dir: str = "visualizations") -> str:
    """
    Create a cognitive profile visualization.
    
    Args:
        conversation: Parsed conversation data
        output_dir: Directory to save visualization outputs
        
    Returns:
        Path to saved visualization file
    """
    visualizer = DataVisualizer(output_dir=output_dir)
    fig = visualizer.create_cognitive_profile(conversation)
    
    if fig:
        conv_id = conversation.get('id', 'unknown')
        return os.path.join(output_dir, f"cognitive_profile_{conv_id}.png")
    else:
        return ""

def create_wordcloud(conversation: Dict[str, Any], role: Optional[str] = None, output_dir: str = "visualizations") -> str:
    """
    Create a word cloud visualization for conversation text.
    
    Args:
        conversation: Parsed conversation data
        role: Filter by role ('user' or 'assistant'), or None for all text
        output_dir: Directory to save visualization outputs
        
    Returns:
        Path to saved visualization file
    """
    visualizer = DataVisualizer(output_dir=output_dir)
    fig = visualizer.create_wordcloud(conversation, role=role)
    
    if fig:
        conv_id = conversation.get('id', 'unknown')
        role_suffix = f"_{role}" if role else ""
        return os.path.join(output_dir, f"wordcloud{role_suffix}_{conv_id}.png")
    else:
        return ""

def visualize_conversations_batch(conversations: List[Dict[str, Any]], output_dir: str = "visualizations") -> Dict[str, List[str]]:
    """
    Create visualizations for a batch of conversations.
    
    Args:
        conversations: List of parsed conversations
        output_dir: Directory to save visualization outputs
        
    Returns:
        Dictionary mapping conversation IDs to lists of visualization files
    """
    visualizer = DataVisualizer(output_dir=output_dir)
    results = {}
    
    for conv in conversations:
        conv_id = conv.get('id', 'unknown')
        results[conv_id] = []
        
        # Create summary visualization
        fig = visualizer.create_conversation_summary(conv)
        if fig:
            path = os.path.join(output_dir, f"conversation_summary_{conv_id}.png")
            results[conv_id].append(path)
            plt.close(fig)
        
        # Create wordcloud
        fig = visualizer.create_wordcloud(conv)
        if fig:
            path = os.path.join(output_dir, f"wordcloud_{conv_id}.png")
            results[conv_id].append(path)
            plt.close(fig)
        
        # Create cognitive profile
        fig = visualizer.create_cognitive_profile(conv)
        if fig:
            path = os.path.join(output_dir, f"cognitive_profile_{conv_id}.png")
            results[conv_id].append(path)
            plt.close(fig)
    
    # Create comparison visualization
    if len(conversations) > 1:
        fig = visualizer.create_conversation_comparison(conversations, 'message_count')
        if fig:
            path = os.path.join(output_dir, "comparison_message_count.png")
            results['comparisons'] = [path]
            plt.close(fig)
    
    return results
```
