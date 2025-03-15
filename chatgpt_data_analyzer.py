#!/usr/bin/env python3
"""
ChatGPT Data Analyzer - Extract insights from ChatGPT database files

This script extracts insights from the CHATGPT_files.db and dialogueEXP2.db databases.
It demonstrates how to programmatically analyze the conversation data.

Usage:
    python chatgpt_data_analyzer.py

Output:
    Various analysis results will be printed to the console.
    Optionally saves visualizations to the 'analysis_output' directory.
"""

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
import re
from collections import Counter
from wordcloud import WordCloud
import nltk
from nltk.corpus import stopwords
from datetime import datetime

# Create output directory
output_dir = 'analysis_output'
os.makedirs(output_dir, exist_ok=True)

# Initialize NLTK (uncomment if running for the first time)
# nltk.download('stopwords')
# nltk.download('punkt')

def get_db_connection(db_path):
    """Create a database connection to the SQLite database"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def load_files_data():
    """Load data from the CHATGPT_files.db database"""
    conn = get_db_connection('CHATGPT_files.db')
    query = "SELECT id, filename, text_content, format FROM files"
    df = pd.DataFrame(conn.execute(query).fetchall())
    conn.close()
    return df

def load_dialogue_data():
    """Load data from the dialogueEXP2.db database"""
    conn = get_db_connection('dialogueEXP2.db')
    query = "SELECT id, user_ChatGPT_PAIR FROM dialogue"
    df = pd.DataFrame(conn.execute(query).fetchall())
    conn.close()
    return df

def extract_conversations(dialogue_df):
    """Extract user and ChatGPT messages from dialogue data"""
    conversations = []
    
    for _, row in dialogue_df.iterrows():
        text = row['user_ChatGPT_PAIR']
        
        # Split the conversation into user and ChatGPT parts
        parts = re.split(r'(?:^|\n)(?:user|ChatGPT)\n', text, flags=re.IGNORECASE)
        parts = [p.strip() for p in parts if p.strip()]
        
        if parts:
            conversations.append({
                'id': row['id'],
                'parts': parts,
                'full_text': text
            })
    
    return conversations

def extract_topics_from_filenames(files_df):
    """Extract potential topics from filenames"""
    topics = []
    
    for filename in files_df['filename']:
        # Extract first word or characters before special characters
        match = re.search(r'^([A-Za-z0-9]+)', filename)
        if match:
            topics.append(match.group(1))
    
    return topics

def analyze_word_frequency(files_df, dialogue_df):
    """Analyze word frequency across all conversations"""
    # Combine all text
    all_text = " ".join(files_df['text_content'].astype(str))
    if 'user_ChatGPT_PAIR' in dialogue_df.columns:
        all_text += " " + " ".join(dialogue_df['user_ChatGPT_PAIR'].astype(str))
    
    # Tokenize
    words = re.findall(r'\b[A-Za-z]{3,}\b', all_text.lower())
    
    # Remove stopwords
    stop_words = set(stopwords.words('english'))
    custom_stopwords = {'user', 'chatgpt', 'would', 'could', 'also', 'using', 'used'}
    stop_words.update(custom_stopwords)
    
    filtered_words = [word for word in words if word not in stop_words]
    
    # Count words
    word_counts = Counter(filtered_words)
    
    return word_counts

def generate_word_cloud(word_counts):
    """Generate and save word cloud from word counts"""
    wordcloud = WordCloud(width=1200, height=800, background_color='white', max_words=100).generate_from_frequencies(word_counts)
    
    plt.figure(figsize=(12, 8))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(f'{output_dir}/wordcloud.png', dpi=300)
    plt.close()

def plot_top_topics(topics):
    """Plot top conversation topics"""
    topic_counts = Counter(topics)
    top_topics = topic_counts.most_common(15)
    
    labels = [item[0] for item in top_topics]
    values = [item[1] for item in top_topics]
    
    plt.figure(figsize=(12, 8))
    bars = plt.bar(labels, values, color='skyblue')
    plt.xticks(rotation=45, ha='right')
    plt.xlabel('Topic Prefix')
    plt.ylabel('Frequency')
    plt.title('Most Common Topics from Filenames')
    plt.tight_layout()
    
    # Add value labels on top of bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                 f'{height:.0f}', ha='center', va='bottom')
    
    plt.savefig(f'{output_dir}/top_topics.png', dpi=300)
    plt.close()

def analyze_message_lengths(conversations):
    """Analyze message lengths in conversations"""
    user_lengths = []
    chatgpt_lengths = []
    
    for conv in conversations:
        parts = conv['parts']
        
        # Simple heuristic: even parts are user, odd parts are ChatGPT
        # This is a simplification and might need adjustment
        for i, part in enumerate(parts):
            if i % 2 == 0:  # User message (starting with 0)
                user_lengths.append(len(part))
            else:  # ChatGPT message
                chatgpt_lengths.append(len(part))
    
    plt.figure(figsize=(12, 6))
    
    plt.subplot(1, 2, 1)
    plt.hist(user_lengths, bins=30, alpha=0.7, color='blue')
    plt.title('User Message Lengths')
    plt.xlabel('Character Count')
    plt.ylabel('Frequency')
    
    plt.subplot(1, 2, 2)
    plt.hist(chatgpt_lengths, bins=30, alpha=0.7, color='green')
    plt.title('ChatGPT Message Lengths')
    plt.xlabel('Character Count')
    plt.ylabel('Frequency')
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/message_lengths.png', dpi=300)
    plt.close()
    
    return {
        'user_avg': np.mean(user_lengths) if user_lengths else 0,
        'chatgpt_avg': np.mean(chatgpt_lengths) if chatgpt_lengths else 0,
        'user_max': max(user_lengths) if user_lengths else 0,
        'chatgpt_max': max(chatgpt_lengths) if chatgpt_lengths else 0
    }

def print_statistics(files_df, dialogue_df, length_stats, word_counts):
    """Print various statistics about the conversations"""
    print("\n" + "="*60)
    print("CHATGPT CONVERSATION ANALYSIS")
    print("="*60)
    
    print(f"\nAnalysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    print("\n" + "-"*60)
    print("GENERAL STATISTICS")
    print("-"*60)
    print(f"Total files in database: {len(files_df)}")
    print(f"Total dialogues in database: {len(dialogue_df)}")
    print(f"Total conversations: {len(files_df) + len(dialogue_df)}")
    
    print("\n" + "-"*60)
    print("MESSAGE LENGTH STATISTICS")
    print("-"*60)
    print(f"Average user message length: {length_stats['user_avg']:.2f} characters")
    print(f"Average ChatGPT message length: {length_stats['chatgpt_avg']:.2f} characters")
    print(f"Longest user message: {length_stats['user_max']} characters")
    print(f"Longest ChatGPT message: {length_stats['chatgpt_max']} characters")
    
    print("\n" + "-"*60)
    print("TOP 20 WORDS")
    print("-"*60)
    for word, count in word_counts.most_common(20):
        print(f"{word}: {count}")

    print("\n" + "-"*60)
    print("VISUALIZATION FILES")
    print("-"*60)
    print(f"Word cloud: {output_dir}/wordcloud.png")
    print(f"Topic distribution: {output_dir}/top_topics.png")
    print(f"Message length distribution: {output_dir}/message_lengths.png")

    print("\n" + "="*60)
    print("Analysis complete! Files saved to the 'analysis_output' directory.")
    print("="*60 + "\n")

def main():
    # Load data
    print("Loading data from databases...")
    files_df = load_files_data()
    dialogue_df = load_dialogue_data()
    
    # Process conversations
    print("Processing conversations...")
    conversations = extract_conversations(dialogue_df)
    topics = extract_topics_from_filenames(files_df)
    
    # Analyze data
    print("Analyzing word frequency...")
    word_counts = analyze_word_frequency(files_df, dialogue_df)
    
    print("Generating visualizations...")
    generate_word_cloud(word_counts)
    plot_top_topics(topics)
    length_stats = analyze_message_lengths(conversations)
    
    # Print statistics
    print_statistics(files_df, dialogue_df, length_stats, word_counts)

if __name__ == "__main__":
    main()
