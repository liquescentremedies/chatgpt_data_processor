#!/usr/bin/env python3
"""
ChatGPT Conversation Summarizer

This script connects to your ChatGPT databases and generates summaries for each conversation
using basic NLP techniques. It creates a new database of summaries that can be viewed or
exported.

Usage:
    python chatgpt_summarizer.py [--export FORMAT]
    
    FORMAT options:
        txt   - Export to individual text files (default)
        csv   - Export to a single CSV file
        json  - Export to a single JSON file
        html  - Export to an HTML report
"""

import sqlite3
import os
import re
import argparse
import json
import time
from datetime import datetime
import nltk
from nltk.tokenize import sent_tokenize
import ssl

# Directory for outputs
SUMMARY_DIR = 'conversation_summaries'
os.makedirs(SUMMARY_DIR, exist_ok=True)

# Database for storing summaries
SUMMARY_DB = 'summaries.db'

def setup_nltk():
    """Set up NLTK resources safely"""
    try:
        # Try to create an unverified SSL context to download NLTK data
        try:
            _create_unverified_https_context = ssl._create_unverified_context
        except AttributeError:
            pass
        else:
            ssl._create_default_https_context = _create_unverified_https_context
        
        # Download necessary NLTK data
        nltk.download('punkt', quiet=True)
    except Exception as e:
        print(f"Warning: NLTK setup failed. Falling back to simpler summarization. ({e})")

def get_db_connection(db_path):
    """Create a database connection to the SQLite database"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def create_summary_db():
    """Create a database to store conversation summaries"""
    conn = sqlite3.connect(SUMMARY_DB)
    c = conn.cursor()
    
    # Create table for summaries
    c.execute('''
        CREATE TABLE IF NOT EXISTS summaries (
            id INTEGER PRIMARY KEY,
            source TEXT NOT NULL,
            source_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            summary TEXT NOT NULL,
            full_text TEXT NOT NULL,
            word_count INTEGER NOT NULL,
            timestamp TEXT NOT NULL
        )
    ''')
    
    conn.commit()
    conn.close()

def extract_sentences(text, max_sentences=3):
    """Extract the most important sentences from text"""
    # Basic extraction - first few sentences
    try:
        sentences = sent_tokenize(text)
        return " ".join(sentences[:max_sentences])
    except:
        # Fallback method if sentence tokenization fails
        first_period = text.find('.')
        if first_period > 0:
            return text[:first_period+1]
        return text[:100] + "..." if len(text) > 100 else text

def summarize_conversation(text, max_length=200):
    """Create a simple summary of the conversation"""
    # Remove user/ChatGPT labels and clean up text
    clean_text = re.sub(r'(?:^|\n)(?:user|ChatGPT)\n', ' ', text, flags=re.IGNORECASE)
    clean_text = re.sub(r'\s+', ' ', clean_text).strip()
    
    # Extract key sentences from the beginning
    lead_summary = extract_sentences(clean_text)
    
    # Truncate if too long
    if len(lead_summary) > max_length:
        lead_summary = lead_summary[:max_length] + "..."
    
    return lead_summary

def get_conversation_title(text, max_length=50):
    """Extract or generate a title for the conversation"""
    # Try to get the first line
    first_line = text.split('\n', 1)[0].strip()
    
    # Remove user/ChatGPT prefixes if present
    first_line = re.sub(r'^(?:user|ChatGPT)\s*', '', first_line, flags=re.IGNORECASE)
    
    # Truncate if too long
    if len(first_line) > max_length:
        first_line = first_line[:max_length] + "..."
    
    return first_line if first_line else "Untitled Conversation"

def word_count(text):
    """Count words in text"""
    return len(re.findall(r'\b\w+\b', text))

def process_files_conversations():
    """Process and summarize conversations from the files database"""
    print("Processing conversations from CHATGPT_files.db...")
    try:
        conn = get_db_connection('CHATGPT_files.db')
        cursor = conn.execute("SELECT id, filename, text_content FROM files")
        
        summaries = []
        for row in cursor:
            conversation_id = row['id']
            filename = row['filename']
            text = row['text_content']
            
            # Generate summary
            summary = summarize_conversation(text)
            # Use filename as title, or generate one if needed
            title = filename.replace('.txt', '') if filename else get_conversation_title(text)
            
            summaries.append({
                'source': 'files',
                'source_id': conversation_id,
                'title': title,
                'summary': summary,
                'full_text': text,
                'word_count': word_count(text),
                'timestamp': datetime.now().isoformat()
            })
            
            print(f"  Processed: {title}")
        
        conn.close()
        return summaries
    except Exception as e:
        print(f"Error processing files conversations: {e}")
        return []

def process_dialogue_conversations():
    """Process and summarize conversations from the dialogue database"""
    print("Processing conversations from dialogueEXP2.db...")
    try:
        conn = get_db_connection('dialogueEXP2.db')
        cursor = conn.execute("SELECT id, user_ChatGPT_PAIR FROM dialogue")
        
        summaries = []
        for row in cursor:
            conversation_id = row['id']
            text = row['user_ChatGPT_PAIR']
            
            # Generate summary
            summary = summarize_conversation(text)
            title = get_conversation_title(text)
            
            summaries.append({
                'source': 'dialogue',
                'source_id': conversation_id,
                'title': title,
                'summary': summary,
                'full_text': text,
                'word_count': word_count(text),
                'timestamp': datetime.now().isoformat()
            })
            
            print(f"  Processed: {title}")
        
        conn.close()
        return summaries
    except Exception as e:
        print(f"Error processing dialogue conversations: {e}")
        return []

def save_summaries(summaries):
    """Save summaries to the database"""
    if not summaries:
        print("No summaries to save.")
        return
    
    conn = sqlite3.connect(SUMMARY_DB)
    c = conn.cursor()
    
    for summary in summaries:
        c.execute('''
            INSERT INTO summaries 
            (source, source_id, title, summary, full_text, word_count, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            summary['source'],
            summary['source_id'],
            summary['title'],
            summary['summary'],
            summary['full_text'],
            summary['word_count'],
            summary['timestamp']
        ))
    
    conn.commit()
    conn.close()
    
    print(f"Saved {len(summaries)} summaries to {SUMMARY_DB}")

def export_to_txt(summaries):
    """Export summaries to individual text files"""
    txt_dir = os.path.join(SUMMARY_DIR, 'txt')
    os.makedirs(txt_dir, exist_ok=True)
    
    for i, summary in enumerate(summaries):
        # Create safe filename
        safe_title = re.sub(r'[^\w\s-]', '', summary['title']).strip().replace(' ', '_')
        filename = f"{i+1:04d}_{safe_title[:30]}.txt"
        filepath = os.path.join(txt_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"Title: {summary['title']}\n")
            f.write(f"Source: {summary['source']} (ID: {summary['source_id']})\n")
            f.write(f"Word Count: {summary['word_count']}\n")
            f.write(f"Date: {summary['timestamp']}\n")
            f.write("\n" + "="*50 + "\n\n")
            f.write("SUMMARY:\n")
            f.write(summary['summary'])
            f.write("\n\n" + "="*50 + "\n\n")
            f.write("FULL CONVERSATION:\n")
            f.write(summary['full_text'])
    
    print(f"Exported {len(summaries)} summaries to text files in {txt_dir}")

def export_to_csv(summaries):
    """Export summaries to a CSV file"""
    csv_path = os.path.join(SUMMARY_DIR, 'summaries.csv')
    
    # Simple CSV export (without using pandas)
    with open(csv_path, 'w', encoding='utf-8') as f:
        # Write header
        f.write("id,source,source_id,title,summary,word_count,timestamp\n")
        
        # Write data
        for i, summary in enumerate(summaries):
            # Escape commas and quotes in text fields
            title = '"' + summary["title"].replace('"', '""') + '"'
            summary_text = '"' + summary["summary"].replace('"', '""') + '"'
            
            f.write(f"{i+1},{summary['source']},{summary['source_id']},{title},{summary_text},{summary['word_count']},{summary['timestamp']}\n")
    
    print(f"Exported summaries to CSV file: {csv_path}")

def export_to_json(summaries):
    """Export summaries to a JSON file"""
    json_path = os.path.join(SUMMARY_DIR, 'summaries.json')
    
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(summaries, f, indent=2)
    
    print(f"Exported summaries to JSON file: {json_path}")

def export_to_html(summaries):
    """Export summaries to an HTML report"""
    html_path = os.path.join(SUMMARY_DIR, 'summary_report.html')
    
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write('''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ChatGPT Conversation Summaries</title>
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; max-width: 1200px; margin: 0 auto; padding: 20px; }
        header { text-align: center; margin-bottom: 30px; }
        .summary-card { border: 1px solid #ddd; border-radius: 5px; padding: 15px; margin-bottom: 20px; }
        .summary-title { font-size: 1.2em; font-weight: bold; margin-bottom: 10px; }
        .summary-meta { color: #666; font-size: 0.9em; margin-bottom: 10px; }
        .summary-text { background-color: #f9f9f9; padding: 10px; border-radius: 5px; margin-bottom: 15px; }
        .toggle-full { cursor: pointer; color: blue; text-decoration: underline; }
        .full-text { display: none; white-space: pre-wrap; background-color: #f5f5f5; padding: 10px; border-radius: 5px; margin-top: 10px; }
        .search-box { margin-bottom: 20px; padding: 10px; }
        #search-input { width: 100%; padding: 8px; font-size: 16px; }
        .highlight { background-color: yellow; }
    </style>
</head>
<body>
    <header>
        <h1>ChatGPT Conversation Summaries</h1>
        <p>Generated on ''' + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + '''</p>
        <div class="search-box">
            <input type="text" id="search-input" placeholder="Search in summaries..." onkeyup="searchSummaries()">
        </div>
    </header>
    <main>''')
        
        for i, summary in enumerate(summaries):
            f.write(f'''
        <div class="summary-card" id="summary-{i+1}">
            <div class="summary-title">{summary['title']}</div>
            <div class="summary-meta">
                Source: {summary['source']} (ID: {summary['source_id']}) | 
                Word Count: {summary['word_count']} | 
                Date: {summary['timestamp']}
            </div>
            <div class="summary-text">{summary['summary']}</div>
            <div class="toggle-full" onclick="toggleFullText('full-{i+1}')">Show full conversation</div>
            <div class="full-text" id="full-{i+1}">{summary['full_text']}</div>
        </div>''')
        
        f.write('''
    </main>
    <script>
        function toggleFullText(id) {
            const element = document.getElementById(id);
            const isHidden = element.style.display === 'none' || element.style.display === '';
            element.style.display = isHidden ? 'block' : 'none';
            
            const toggleElement = element.previousElementSibling;
            toggleElement.textContent = isHidden ? 'Hide full conversation' : 'Show full conversation';
        }
        
        function searchSummaries() {
            const searchText = document.getElementById('search-input').value.toLowerCase();
            const summaryCards = document.getElementsByClassName('summary-card');
            
            for (let i = 0; i < summaryCards.length; i++) {
                const card = summaryCards[i];
                const title = card.getElementsByClassName('summary-title')[0].textContent.toLowerCase();
                const summary = card.getElementsByClassName('summary-text')[0].textContent.toLowerCase();
                const fullText = card.getElementsByClassName('full-text')[0].textContent.toLowerCase();
                
                if (title.includes(searchText) || summary.includes(searchText) || fullText.includes(searchText)) {
                    card.style.display = '';
                } else {
                    card.style.display = 'none';
                }
            }
        }
    </script>
</body>
</html>''')
    
    print(f"Exported summaries to HTML report: {html_path}")
    return html_path

def load_summaries_from_db():
    """Load summaries from the database"""
    try:
        conn = sqlite3.connect(SUMMARY_DB)
        conn.row_factory = sqlite3.Row
        cursor = conn.execute("SELECT * FROM summaries ORDER BY id")
        
        summaries = []
        for row in cursor:
            summaries.append({
                'source': row['source'],
                'source_id': row['source_id'],
                'title': row['title'],
                'summary': row['summary'],
                'full_text': row['full_text'],
                'word_count': row['word_count'],
                'timestamp': row['timestamp']
            })
        
        conn.close()
        return summaries
    except Exception as e:
        print(f"Error loading summaries from DB: {e}")
        return []

def main():
    parser = argparse.ArgumentParser(description='Generate and export summaries of ChatGPT conversations')
    parser.add_argument('--export', choices=['txt', 'csv', 'json', 'html'], default='txt',
                        help='Export format (default: txt)')
    args = parser.parse_args()
    
    print("ChatGPT Conversation Summarizer")
    print("=" * 40)
    
    # Setup NLTK for better summarization
    setup_nltk()
    
    # Create the summary database
    create_summary_db()
    
    # Process conversations from both databases
    all_summaries = []
    all_summaries.extend(process_files_conversations())
    all_summaries.extend(process_dialogue_conversations())
    
    # Save summaries to database
    save_summaries(all_summaries)
    
    # Load all summaries (including any previously saved ones)
    all_summaries = load_summaries_from_db()
    
    # Export based on format
    if args.export == 'txt':
        export_to_txt(all_summaries)
    elif args.export == 'csv':
        export_to_csv(all_summaries)
    elif args.export == 'json':
        export_to_json(all_summaries)
    elif args.export == 'html':
        html_path = export_to_html(all_summaries)
        # Try to open the HTML file in a browser
        try:
            import webbrowser
            webbrowser.open('file://' + os.path.abspath(html_path))
        except:
            pass
    
    print("\nSummary generation complete!")
    print(f"Processed {len(all_summaries)} conversations.")
    print(f"Summaries are stored in the database: {SUMMARY_DB}")
    print(f"Exports are available in: {SUMMARY_DIR}")

if __name__ == "__main__":
    main()
