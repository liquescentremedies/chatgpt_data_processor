#!/usr/bin/env python3
"""
ChatGPT Full-Text Indexer

This script creates full-text search indexes for your ChatGPT databases
to enable fast and powerful searching capabilities. It uses SQLite's built-in
FTS5 extension to create virtual tables that index your conversation content.

Usage:
    python chatgpt_full_text_indexer.py [--search TERM]
    
    --search TERM    Search the indexed databases for the given term
"""

import sqlite3
import os
import sys
import argparse
import time
import json
from datetime import datetime

# Name for the indexing database
FTS_DB = 'chatgpt_search_index.db'

def get_db_connection(db_path):
    """Create a database connection to the SQLite database"""
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        print(f"Error connecting to database {db_path}: {e}")
        return None

def check_fts5_support():
    """Check if SQLite supports FTS5"""
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    
    try:
        cursor.execute('CREATE VIRTUAL TABLE temp_fts USING fts5(content)')
        conn.close()
        return True
    except sqlite3.Error:
        conn.close()
        return False

def create_index_db():
    """Create the FTS index database"""
    conn = get_db_connection(FTS_DB)
    if not conn:
        return False
    
    try:
        # Create a table to store metadata about our indexes
        conn.execute('''
            CREATE TABLE IF NOT EXISTS index_metadata (
                id INTEGER PRIMARY KEY,
                source_db TEXT NOT NULL,
                source_table TEXT NOT NULL,
                indexed_count INTEGER NOT NULL,
                last_indexed TEXT NOT NULL
            )
        ''')
        
        # Create FTS5 virtual table for CHATGPT_files.db
        conn.execute('''
            CREATE VIRTUAL TABLE IF NOT EXISTS files_fts USING fts5(
                id, 
                filename, 
                text_content, 
                source_id
            )
        ''')
        
        # Create FTS5 virtual table for dialogueEXP2.db
        conn.execute('''
            CREATE VIRTUAL TABLE IF NOT EXISTS dialogue_fts USING fts5(
                id, 
                title,
                text_content,
                source_id
            )
        ''')
        
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"Error creating index database: {e}")
        if conn:
            conn.close()
        return False

def extract_title_from_content(content, max_length=50):
    """Extract a title from conversation content"""
    # Try to get the first line
    first_line = content.split('\n', 1)[0].strip()
    
    # Remove user/ChatGPT prefixes if present
    import re
    first_line = re.sub(r'^(?:user|ChatGPT)\s*', '', first_line, flags=re.IGNORECASE)
    
    # Truncate if too long
    if len(first_line) > max_length:
        first_line = first_line[:max_length] + "..."
    
    return first_line if first_line else "Untitled Conversation"

def index_files_db():
    """Index the CHATGPT_files.db database"""
    print("Indexing CHATGPT_files.db...")
    
    # Connect to the source and target databases
    source_conn = get_db_connection('CHATGPT_files.db')
    if not source_conn:
        return 0
    
    target_conn = get_db_connection(FTS_DB)
    if not target_conn:
        source_conn.close()
        return 0
    
    try:
        # First, clear existing records
        target_conn.execute("DELETE FROM files_fts")
        
        # Get all records from the source database
        cursor = source_conn.execute("SELECT id, filename, text_content FROM files")
        
        # Prepare the insert statement
        insert_stmt = target_conn.prepare('''
            INSERT INTO files_fts (id, filename, text_content, source_id)
            VALUES (?, ?, ?, ?)
        ''')
        
        count = 0
        # Start a transaction for better performance
        target_conn.execute("BEGIN TRANSACTION")
        
        for row in cursor:
            # Insert into the FTS table
            insert_stmt.execute((
                str(count),  # Generate a sequential ID for the FTS table
                row['filename'],
                row['text_content'],
                str(row['id'])  # Store the original ID as source_id
            ))
            count += 1
        
        # Commit the transaction
        target_conn.execute("COMMIT")
        
        # Update metadata
        target_conn.execute('''
            INSERT OR REPLACE INTO index_metadata 
            (source_db, source_table, indexed_count, last_indexed)
            VALUES (?, ?, ?, ?)
        ''', ('CHATGPT_files.db', 'files', count, datetime.now().isoformat()))
        
        target_conn.commit()
        print(f"  Indexed {count} records from CHATGPT_files.db")
        
        source_conn.close()
        target_conn.close()
        return count
    except Exception as e:
        print(f"Error indexing CHATGPT_files.db: {e}")
        if target_conn:
            target_conn.execute("ROLLBACK")
            target_conn.close()
        if source_conn:
            source_conn.close()
        return 0

def index_dialogue_db():
    """Index the dialogueEXP2.db database"""
    print("Indexing dialogueEXP2.db...")
    
    # Connect to the source and target databases
    source_conn = get_db_connection('dialogueEXP2.db')
    if not source_conn:
        return 0
    
    target_conn = get_db_connection(FTS_DB)
    if not target_conn:
        source_conn.close()
        return 0
    
    try:
        # First, clear existing records
        target_conn.execute("DELETE FROM dialogue_fts")
        
        # Get all records from the source database
        cursor = source_conn.execute("SELECT id, user_ChatGPT_PAIR FROM dialogue")
        
        # Prepare the insert statement
        insert_stmt = target_conn.prepare('''
            INSERT INTO dialogue_fts (id, title, text_content, source_id)
            VALUES (?, ?, ?, ?)
        ''')
        
        count = 0
        # Start a transaction for better performance
        target_conn.execute("BEGIN TRANSACTION")
        
        for row in cursor:
            content = row['user_ChatGPT_PAIR']
            title = extract_title_from_content(content)
            
            # Insert into the FTS table
            insert_stmt.execute((
                str(count),  # Generate a sequential ID for the FTS table
                title,
                content,
                str(row['id'])  # Store the original ID as source_id
            ))
            count += 1
        
        # Commit the transaction
        target_conn.execute("COMMIT")
        
        # Update metadata
        target_conn.execute('''
            INSERT OR REPLACE INTO index_metadata 
            (source_db, source_table, indexed_count, last_indexed)
            VALUES (?, ?, ?, ?)
        ''', ('dialogueEXP2.db', 'dialogue', count, datetime.now().isoformat()))
        
        target_conn.commit()
        print(f"  Indexed {count} records from dialogueEXP2.db")
        
        source_conn.close()
        target_conn.close()
        return count
    except Exception as e:
        print(f"Error indexing dialogueEXP2.db: {e}")
        if target_conn:
            target_conn.execute("ROLLBACK")
            target_conn.close()
        if source_conn:
            source_conn.close()
        return 0

def search_index(query, limit=100):
    """Search the index with FTS5 query syntax"""
    conn = get_db_connection(FTS_DB)
    if not conn:
        return []
    
    results = []
    
    try:
        # Search the files index
        files_cursor = conn.execute('''
            SELECT id, filename AS title, snippet(files_fts, 2, '<mark>', '</mark>', '...', 15) AS content_preview, source_id
            FROM files_fts 
            WHERE files_fts MATCH ? 
            ORDER BY rank
            LIMIT ?
        ''', (query, limit // 2))
        
        for row in files_cursor:
            results.append({
                'id': row['source_id'],
                'source': 'files',
                'title': row['title'],
                'preview': row['content_preview'],
                'rank': len(results) + 1
            })
        
        # Search the dialogue index
        dialogue_cursor = conn.execute('''
            SELECT id, title, snippet(dialogue_fts, 2, '<mark>', '</mark>', '...', 15) AS content_preview, source_id
            FROM dialogue_fts 
            WHERE dialogue_fts MATCH ? 
            ORDER BY rank
            LIMIT ?
        ''', (query, limit // 2))
        
        for row in dialogue_cursor:
            results.append({
                'id': row['source_id'],
                'source': 'dialogue',
                'title': row['title'],
                'preview': row['content_preview'],
                'rank': len(results) + 1
            })
        
        conn.close()
        
        # Sort by relevance
        results.sort(key=lambda x: x['rank'])
        
        return results
    except Exception as e:
        print(f"Error searching index: {e}")
        if conn:
            conn.close()
        return []

def get_index_statistics():
    """Get statistics about the indexed data"""
    conn = get_db_connection(FTS_DB)
    if not conn:
        return {}
    
    try:
        stats = {
            'total_indexed': 0,
            'files_count': 0,
            'dialogue_count': 0,
            'last_indexed': None,
            'sources': []
        }
        
        for row in conn.execute("SELECT * FROM index_metadata"):
            stats['sources'].append({
                'db': row['source_db'],
                'table': row['source_table'],
                'count': row['indexed_count'],
                'last_indexed': row['last_indexed']
            })
            
            stats['total_indexed'] += row['indexed_count']
            
            if row['source_db'] == 'CHATGPT_files.db':
                stats['files_count'] = row['indexed_count']
            elif row['source_db'] == 'dialogueEXP2.db':
                stats['dialogue_count'] = row['indexed_count']
            
            if not stats['last_indexed'] or row['last_indexed'] > stats['last_indexed']:
                stats['last_indexed'] = row['last_indexed']
        
        conn.close()
        return stats
    except Exception as e:
        print(f"Error getting index statistics: {e}")
        if conn:
            conn.close()
        return {}

def print_search_results(results):
    """Print search results to the console"""
    if not results:
        print("No results found.")
        return
    
    print(f"\nFound {len(results)} results:\n")
    
    for i, result in enumerate(results):
        print(f"{i+1}. [{result['source']}] {result['title']}")
        
        # Clean up the preview for terminal display
        import re
        preview = re.sub(r'</?mark>', '\033[1;33m', result['preview'])
        preview = preview.replace('\033[1;33m\033[1;33m', '\033[0m')
        if not preview.endswith('\033[0m'):
            preview += '\033[0m'
        
        print(f"   {preview}")
        print()

def print_search_help():
    """Print help text for FTS5 search syntax"""
    print("""
Full-Text Search Help
=====================

Basic Searches:
  word             - Find entries containing 'word'
  word1 word2      - Find entries containing both 'word1' AND 'word2'
  "exact phrase"   - Find entries with the exact phrase

Advanced Syntax:
  word1 OR word2   - Find entries with either 'word1' OR 'word2'
  word*            - Prefix search (finds 'words', 'wordsmith', etc.)
  NOT word         - Exclude entries containing 'word'
  NEAR(word1,word2)- Find where 'word1' is near 'word2'

Examples:
  python chatgpt_full_text_indexer.py --search "machine learning"
  python chatgpt_full_text_indexer.py --search "python OR javascript"
  python chatgpt_full_text_indexer.py --search "code NOT python"
  python chatgpt_full_text_indexer.py --search "NEAR(openai,gpt)"
""")

def interactive_search():
    """Run an interactive search interface"""
    print("\nChatGPT Full-Text Search")
    print("=" * 40)
    
    stats = get_index_statistics()
    if stats:
        print(f"Indexed entries: {stats['total_indexed']} total "
              f"({stats['files_count']} from files, {stats['dialogue_count']} from dialogue)")
        if stats['last_indexed']:
            print(f"Last indexed: {stats['last_indexed']}")
    print("\nType 'help' for search syntax, 'exit' to quit")
    
    while True:
        query = input("\nSearch query: ").strip()
        
        if not query:
            continue
        elif query.lower() == 'exit':
            print("\nExiting search. Goodbye!")
            break
        elif query.lower() == 'help':
            print_search_help()
            continue
        
        start_time = time.time()
        results = search_index(query)
        search_time = time.time() - start_time
        
        print_search_results(results)
        print(f"Search completed in {search_time:.3f} seconds")

def main():
    parser = argparse.ArgumentParser(description='ChatGPT Full-Text Indexer')
    parser.add_argument('--search', help='Search the indexed databases')
    parser.add_argument('--rebuild', action='store_true', help='Force rebuild of the index')
    args = parser.parse_args()
    
    # Check if SQLite supports FTS5
    if not check_fts5_support():
        print("ERROR: Your SQLite version does not support FTS5.")
        print("Please upgrade to a newer version of SQLite to use this tool.")
        return 1
    
    # If the index DB doesn't exist or rebuild is requested, create and populate it
    if not os.path.exists(FTS_DB) or args.rebuild:
        print("Creating full-text search index...")
        if not create_index_db():
            print("Failed to create index database.")
            return 1
        
        files_count = index_files_db()
        dialogue_count = index_dialogue_db()
        
        if files_count == 0 and dialogue_count == 0:
            print("No entries were indexed. Please check your database files.")
            return 1
        
        print(f"Indexing complete! Indexed {files_count + dialogue_count} total entries.")
    
    # If a search term is provided, search the index
    if args.search:
        results = search_index(args.search)
        print_search_results(results)
    elif not args.rebuild:  # If not rebuilding or searching, start interactive mode
        interactive_search()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
