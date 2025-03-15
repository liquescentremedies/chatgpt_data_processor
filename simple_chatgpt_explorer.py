#!/usr/bin/env python3
"""
Simple ChatGPT Database Explorer

A lightweight tool to explore and search your ChatGPT conversations 
without requiring additional dependencies beyond the Python standard library.

Usage:
    python simple_chatgpt_explorer.py [--serve]
    
    --serve    Start a simple HTTP server to browse conversations in a web browser
"""

import sqlite3
import os
import re
import argparse
import json
import webbrowser
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading
import random
import string
from html import escape

# Constants
HTML_DIR = 'explorer_html'
PORT = 8000

def get_db_connection(db_path):
    """Create a database connection to the SQLite database"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def search_conversations(query, limit=100):
    """Search conversations in both databases"""
    results = []
    
    # Search in CHATGPT_files.db
    try:
        conn = get_db_connection('CHATGPT_files.db')
        file_results = conn.execute(
            "SELECT id, filename, substr(text_content, 1, 500) as content_preview FROM files "
            "WHERE text_content LIKE ? ORDER BY id LIMIT ?", 
            (f'%{query}%', limit)
        ).fetchall()
        
        for row in file_results:
            results.append({
                'id': row['id'],
                'source': 'files',
                'title': row['filename'],
                'preview': row['content_preview']
            })
        conn.close()
    except Exception as e:
        print(f"Error searching CHATGPT_files.db: {e}")
    
    # Search in dialogueEXP2.db
    try:
        conn = get_db_connection('dialogueEXP2.db')
        dialogue_results = conn.execute(
            "SELECT id, substr(user_ChatGPT_PAIR, 1, 500) as content_preview FROM dialogue "
            "WHERE user_ChatGPT_PAIR LIKE ? ORDER BY id LIMIT ?", 
            (f'%{query}%', limit)
        ).fetchall()
        
        for row in dialogue_results:
            preview = row['content_preview']
            # Extract a title from the first line of content
            title = preview.split('\n')[0] if '\n' in preview else preview[:50] + '...'
            
            results.append({
                'id': row['id'],
                'source': 'dialogue',
                'title': title,
                'preview': preview
            })
        conn.close()
    except Exception as e:
        print(f"Error searching dialogueEXP2.db: {e}")
    
    return results

def get_conversation(source, id):
    """Get a full conversation by ID and source"""
    if source == 'files':
        try:
            conn = get_db_connection('CHATGPT_files.db')
            result = conn.execute(
                "SELECT filename, text_content FROM files WHERE id = ?", (id,)
            ).fetchone()
            conn.close()
            
            if result:
                return {
                    'title': result['filename'],
                    'content': result['text_content']
                }
        except Exception as e:
            print(f"Error retrieving conversation from CHATGPT_files.db: {e}")
    
    elif source == 'dialogue':
        try:
            conn = get_db_connection('dialogueEXP2.db')
            result = conn.execute(
                "SELECT user_ChatGPT_PAIR FROM dialogue WHERE id = ?", (id,)
            ).fetchone()
            conn.close()
            
            if result:
                content = result['user_ChatGPT_PAIR']
                title = content.split('\n')[0] if '\n' in content else content[:50] + '...'
                return {
                    'title': title,
                    'content': content
                }
        except Exception as e:
            print(f"Error retrieving conversation from dialogueEXP2.db: {e}")
    
    return None

def count_conversations():
    """Count the total number of conversations in both databases"""
    total_count = 0
    
    try:
        conn = get_db_connection('CHATGPT_files.db')
        file_count = conn.execute("SELECT COUNT(*) as count FROM files").fetchone()['count']
        total_count += file_count
        conn.close()
    except Exception as e:
        print(f"Error counting conversations in CHATGPT_files.db: {e}")
    
    try:
        conn = get_db_connection('dialogueEXP2.db')
        dialogue_count = conn.execute("SELECT COUNT(*) as count FROM dialogue").fetchone()['count']
        total_count += dialogue_count
        conn.close()
    except Exception as e:
        print(f"Error counting conversations in dialogueEXP2.db: {e}")
    
    return total_count

def create_index_html():
    """Create the main HTML file for the web interface"""
    os.makedirs(HTML_DIR, exist_ok=True)
    
    with open(os.path.join(HTML_DIR, 'index.html'), 'w') as f:
        f.write('''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ChatGPT Database Explorer</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            max-width: 1200px;
            margin: 0 auto;
        }
        .container {
            display: flex;
            flex-direction: column;
            min-height: 100vh;
        }
        header {
            background-color: #f5f5f5;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 20px;
            text-align: center;
        }
        h1 {
            margin: 0;
            color: #333;
        }
        .search-container {
            margin-bottom: 20px;
        }
        .search-box {
            width: 70%;
            padding: 10px;
            font-size: 16px;
            border: 1px solid #ddd;
            border-radius: 4px;
        }
        .search-button {
            padding: 10px 20px;
            background-color: #4CAF50;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
        }
        .search-button:hover {
            background-color: #45a049;
        }
        .main-content {
            display: flex;
            flex: 1;
        }
        .results-panel {
            flex: 1;
            margin-right: 20px;
            overflow-y: auto;
            max-height: 70vh;
        }
        .detail-panel {
            flex: 2;
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 20px;
            overflow-y: auto;
            max-height: 70vh;
            white-space: pre-wrap;
        }
        .result-item {
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 10px;
            margin-bottom: 10px;
            cursor: pointer;
            transition: background-color 0.2s;
        }
        .result-item:hover {
            background-color: #f9f9f9;
        }
        .result-title {
            font-weight: bold;
            margin-bottom: 5px;
        }
        .result-preview {
            color: #666;
            overflow: hidden;
            text-overflow: ellipsis;
            display: -webkit-box;
            -webkit-line-clamp: 3;
            -webkit-box-orient: vertical;
        }
        .highlight {
            background-color: yellow;
            font-weight: bold;
        }
        .detail-title {
            font-size: 1.5em;
            margin-bottom: 10px;
            padding-bottom: 10px;
            border-bottom: 1px solid #ddd;
        }
        .detail-content {
            padding: 10px 0;
        }
        .loading {
            text-align: center;
            padding: 20px;
            font-style: italic;
            color: #666;
        }
        footer {
            margin-top: 20px;
            text-align: center;
            color: #666;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>ChatGPT Database Explorer</h1>
            <p>Search and explore your ChatGPT conversations</p>
        </header>
        
        <div class="search-container">
            <input type="text" id="searchBox" class="search-box" placeholder="Enter search term...">
            <button id="searchButton" class="search-button">Search</button>
        </div>
        
        <div class="main-content">
            <div class="results-panel" id="resultsPanel">
                <p>Enter a search term above to find conversations.</p>
            </div>
            
            <div class="detail-panel" id="detailPanel">
                <div class="detail-title" id="detailTitle">No conversation selected</div>
                <div class="detail-content" id="detailContent">
                    Select a conversation from the search results to view its contents.
                </div>
            </div>
        </div>
        
        <footer>
            <p>Simple ChatGPT Database Explorer | Generated on ''' + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + '''</p>
        </footer>
    </div>
    
    <script>
        document.getElementById('searchButton').addEventListener('click', performSearch);
        document.getElementById('searchBox').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                performSearch();
            }
        });
        
        function performSearch() {
            const searchTerm = document.getElementById('searchBox').value.trim();
            if (!searchTerm) return;
            
            const resultsPanel = document.getElementById('resultsPanel');
            resultsPanel.innerHTML = '<div class="loading">Searching...</div>';
            
            fetch(`/search?q=${encodeURIComponent(searchTerm)}`)
                .then(response => response.json())
                .then(data => {
                    displayResults(data.results, searchTerm);
                })
                .catch(error => {
                    resultsPanel.innerHTML = `<p>Error performing search: ${error}</p>`;
                });
        }
        
        function displayResults(results, searchTerm) {
            const resultsPanel = document.getElementById('resultsPanel');
            resultsPanel.innerHTML = '';
            
            if (results.length === 0) {
                resultsPanel.innerHTML = '<p>No results found.</p>';
                return;
            }
            
            for (const result of results) {
                const resultItem = document.createElement('div');
                resultItem.className = 'result-item';
                resultItem.innerHTML = `
                    <div class="result-title">${highlightText(result.title, searchTerm)}</div>
                    <div class="result-preview">${highlightText(result.preview, searchTerm)}</div>
                    <small>Source: ${result.source}, ID: ${result.id}</small>
                `;
                
                resultItem.addEventListener('click', function() {
                    loadConversation(result.source, result.id);
                });
                
                resultsPanel.appendChild(resultItem);
            }
        }
        
        function loadConversation(source, id) {
            const detailTitle = document.getElementById('detailTitle');
            const detailContent = document.getElementById('detailContent');
            
            detailTitle.textContent = 'Loading...';
            detailContent.textContent = '';
            
            fetch(`/conversation?source=${encodeURIComponent(source)}&id=${encodeURIComponent(id)}`)
                .then(response => response.json())
                .then(data => {
                    detailTitle.textContent = data.title;
                    detailContent.textContent = data.content;
                })
                .catch(error => {
                    detailTitle.textContent = 'Error';
                    detailContent.textContent = `Failed to load conversation: ${error}`;
                });
        }
        
        function highlightText(text, searchTerm) {
            if (!searchTerm || !text) return text;
            
            // Simple case-insensitive replacement
            const regex = new RegExp(searchTerm.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi');
            return text.replace(regex, match => `<span class="highlight">${match}</span>`);
        }
    </script>
</body>
</html>''')

    return os.path.join(HTML_DIR, 'index.html')

class ChatGPTExplorerHandler(SimpleHTTPRequestHandler):
    """Custom HTTP request handler for the explorer"""
    
    def __init__(self, *args, **kwargs):
        self.directory = HTML_DIR
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        """Handle GET requests"""
        if self.path == '/':
            self.path = '/index.html'
            return super().do_GET()
        
        elif self.path.startswith('/search'):
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            # Parse query parameter
            query = ''
            if '?' in self.path:
                query_params = self.path.split('?', 1)[1]
                for param in query_params.split('&'):
                    if '=' in param:
                        name, value = param.split('=', 1)
                        if name == 'q':
                            import urllib.parse
                            query = urllib.parse.unquote_plus(value)
            
            results = search_conversations(query)
            response = json.dumps({'results': results})
            self.wfile.write(response.encode())
            return
        
        elif self.path.startswith('/conversation'):
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            # Parse query parameters
            source = ''
            id = ''
            if '?' in self.path:
                query_params = self.path.split('?', 1)[1]
                for param in query_params.split('&'):
                    if '=' in param:
                        name, value = param.split('=', 1)
                        if name == 'source':
                            import urllib.parse
                            source = urllib.parse.unquote_plus(value)
                        elif name == 'id':
                            id = value
            
            conversation = get_conversation(source, id)
            if conversation:
                response = json.dumps({
                    'title': conversation['title'],
                    'content': conversation['content']
                })
            else:
                response = json.dumps({
                    'title': 'Not Found',
                    'content': 'Conversation not found'
                })
            
            self.wfile.write(response.encode())
            return
        
        else:
            return super().do_GET()

def interactive_mode():
    """Run the explorer in interactive terminal mode"""
    print("\nChatGPT Database Explorer")
    print("=" * 40)
    
    total_conversations = count_conversations()
    print(f"Total conversations found: {total_conversations}")
    
    while True:
        print("\nOptions:")
        print("1. Search conversations")
        print("2. View conversation by ID")
        print("3. Exit")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == '1':
            query = input("\nEnter search term: ").strip()
            results = search_conversations(query)
            
            if not results:
                print("No results found.")
                continue
            
            print(f"\nFound {len(results)} results:")
            for i, result in enumerate(results):
                print(f"{i+1}. [{result['source']}] {result['title']}")
            
            view_choice = input("\nEnter number to view (or 0 to return to menu): ").strip()
            try:
                choice_num = int(view_choice)
                if 1 <= choice_num <= len(results):
                    result = results[choice_num-1]
                    conversation = get_conversation(result['source'], result['id'])
                    
                    if conversation:
                        print("\n" + "="*40)
                        print(f"Title: {conversation['title']}")
                        print("="*40)
                        print(conversation['content'])
                    else:
                        print("Conversation not found.")
            except ValueError:
                print("Invalid choice.")
        
        elif choice == '2':
            source = input("\nEnter source (files/dialogue): ").strip().lower()
            if source not in ['files', 'dialogue']:
                print("Invalid source. Must be 'files' or 'dialogue'.")
                continue
            
            id_str = input("Enter ID: ").strip()
            try:
                id_num = int(id_str)
                conversation = get_conversation(source, id_num)
                
                if conversation:
                    print("\n" + "="*40)
                    print(f"Title: {conversation['title']}")
                    print("="*40)
                    print(conversation['content'])
                else:
                    print("Conversation not found.")
            except ValueError:
                print("Invalid ID. Must be a number.")
        
        elif choice == '3':
            print("\nExiting ChatGPT Database Explorer. Goodbye!")
            break
        
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")

def web_mode():
    """Run the explorer in web browser mode"""
    index_path = create_index_html()
    
    # Start the server in a separate thread
    server_address = ('', PORT)
    httpd = HTTPServer(server_address, ChatGPTExplorerHandler)
    
    server_thread = threading.Thread(target=httpd.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    print(f"\nServer started at http://localhost:{PORT}")
    print("Open this URL in your browser to use the ChatGPT Database Explorer")
    print("Press Ctrl+C to stop the server")
    
    # Open the browser
    webbrowser.open(f'http://localhost:{PORT}')
    
    try:
        # Keep the main thread alive until Ctrl+C
        while True:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down server...")
        httpd.shutdown()
        print("Server stopped. Goodbye!")

def main():
    parser = argparse.ArgumentParser(description='Simple ChatGPT Database Explorer')
    parser.add_argument('--serve', action='store_true', help='Start web server interface')
    args = parser.parse_args()
    
    if args.serve:
        web_mode()
    else:
        interactive_mode()

if __name__ == "__main__":
    main()
