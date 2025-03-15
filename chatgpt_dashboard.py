import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import io
import base64
from flask import Flask, render_template, request, jsonify
from wordcloud import WordCloud
import re
import os
from collections import Counter
import json
from datetime import datetime

app = Flask(__name__)

# Ensure the static and templates directories exist
os.makedirs('static', exist_ok=True)
os.makedirs('templates', exist_ok=True)

def get_db_connection(db_path):
    """Create a database connection to the SQLite database"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn

def search_conversations(query, limit=100):
    """Search conversations in both databases"""
    results = []
    
    # Search in CHATGPT_files.db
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
            'preview': row['content_preview'],
            'highlight': highlight_search_term(row['content_preview'], query)
        })
    conn.close()
    
    # Search in dialogueEXP2.db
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
            'preview': preview,
            'highlight': highlight_search_term(preview, query)
        })
    conn.close()
    
    return results

def highlight_search_term(text, query):
    """Highlight the search term in the text"""
    if not query or not text:
        return text
    
    # Simple case-insensitive replacement
    pattern = re.compile(re.escape(query), re.IGNORECASE)
    return pattern.sub(f'<mark>{query}</mark>', text)

def get_conversation_by_id(source, id):
    """Get full conversation by ID and source"""
    if source == 'files':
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
    
    elif source == 'dialogue':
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
    
    return None

def generate_word_cloud():
    """Generate word cloud from all conversations"""
    all_text = ""
    
    # Get text from CHATGPT_files.db
    conn = get_db_connection('CHATGPT_files.db')
    files_results = conn.execute("SELECT text_content FROM files").fetchall()
    conn.close()
    
    for row in files_results:
        all_text += " " + row['text_content']
    
    # Get text from dialogueEXP2.db
    conn = get_db_connection('dialogueEXP2.db')
    dialogue_results = conn.execute("SELECT user_ChatGPT_PAIR FROM dialogue").fetchall()
    conn.close()
    
    for row in dialogue_results:
        all_text += " " + row['user_ChatGPT_PAIR']
    
    # Generate word cloud
    stopwords = {'the', 'a', 'to', 'and', 'is', 'in', 'it', 'I', 'that', 'had', 'on', 'for', 'you', 'ChatGPT', 'user', 'of', 'with', 'as', 'are', 'this', 'be', 'from', 'have', 'at', 'or', 'was', 'by', 'they', 'an', 'but', 'not', 'if', 'were', 'we', 'what', 'when', 'how', 'there', 'can', 'all', 'been', 'would', 'their', 'will', 'which', 'your', 'has'}
    wordcloud = WordCloud(width=800, height=400, background_color='white', stopwords=stopwords, max_words=100).generate(all_text)
    
    # Save the word cloud to a base64 encoded image
    img = io.BytesIO()
    plt.figure(figsize=(10, 5))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(img, format='png')
    plt.close()
    img.seek(0)
    
    return base64.b64encode(img.getvalue()).decode()

def get_conversation_stats():
    """Get statistics about the conversations"""
    stats = {
        'total_files': 0,
        'total_dialogues': 0,
        'topic_distribution': {},
        'average_length': 0
    }
    
    # Get stats from CHATGPT_files.db
    conn = get_db_connection('CHATGPT_files.db')
    stats['total_files'] = conn.execute("SELECT COUNT(*) FROM files").fetchone()[0]
    
    # Extract topics from filenames
    topics = []
    for row in conn.execute("SELECT filename FROM files").fetchall():
        filename = row['filename']
        # Extract potential topic from filename (before first space or special character)
        match = re.search(r'^([A-Za-z0-9]+)', filename)
        if match:
            topics.append(match.group(1))
    
    # Close connection
    conn.close()
    
    # Get stats from dialogueEXP2.db
    conn = get_db_connection('dialogueEXP2.db')
    stats['total_dialogues'] = conn.execute("SELECT COUNT(*) FROM dialogue").fetchone()[0]
    
    # Get average length of conversations
    total_length = 0
    count = 0
    
    # From files
    conn = get_db_connection('CHATGPT_files.db')
    for row in conn.execute("SELECT length(text_content) as len FROM files").fetchall():
        total_length += row['len']
        count += 1
    conn.close()
    
    # From dialogue
    conn = get_db_connection('dialogueEXP2.db')
    for row in conn.execute("SELECT length(user_ChatGPT_PAIR) as len FROM dialogue").fetchall():
        total_length += row['len']
        count += 1
    conn.close()
    
    if count > 0:
        stats['average_length'] = total_length / count
    
    # Get topic distribution
    topic_counter = Counter(topics)
    stats['topic_distribution'] = {k: v for k, v in topic_counter.most_common(10)}
    
    return stats

@app.route('/')
def index():
    """Render the home page"""
    return render_template('index.html')

@app.route('/search')
def search():
    """Search the conversations"""
    query = request.args.get('q', '')
    if not query:
        return jsonify({'results': []})
    
    results = search_conversations(query)
    return jsonify({'results': results})

@app.route('/conversation/<source>/<int:id>')
def get_conversation(source, id):
    """Get a specific conversation"""
    conversation = get_conversation_by_id(source, id)
    if conversation:
        return jsonify(conversation)
    return jsonify({'error': 'Conversation not found'}), 404

@app.route('/wordcloud')
def wordcloud():
    """Generate and return word cloud"""
    word_cloud_b64 = generate_word_cloud()
    return jsonify({'wordcloud': word_cloud_b64})

@app.route('/stats')
def stats():
    """Get statistics about the conversations"""
    return jsonify(get_conversation_stats())

# Create HTML templates
with open('templates/index.html', 'w') as f:
    f.write("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ChatGPT Conversation Dashboard</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.2.3/dist/css/bootstrap.min.css">
    <style>
        body { padding-top: 20px; }
        .conversation { margin-bottom: 20px; }
        #wordcloud-img { max-width: 100%; height: auto; }
        .search-result { cursor: pointer; }
        .search-result:hover { background-color: #f8f9fa; }
        .nav-tabs { margin-bottom: 20px; }
        #conversation-viewer { max-height: 600px; overflow-y: auto; white-space: pre-wrap; }
        mark { background-color: yellow; }
    </style>
</head>
<body>
    <div class="container">
        <h1 class="mb-4">ChatGPT Conversation Dashboard</h1>
        
        <ul class="nav nav-tabs" id="myTabs" role="tablist">
            <li class="nav-item" role="presentation">
                <button class="nav-link active" id="search-tab" data-bs-toggle="tab" data-bs-target="#search" 
                        type="button" role="tab" aria-controls="search" aria-selected="true">Search</button>
            </li>
            <li class="nav-item" role="presentation">
                <button class="nav-link" id="analytics-tab" data-bs-toggle="tab" data-bs-target="#analytics" 
                        type="button" role="tab" aria-controls="analytics" aria-selected="false">Analytics</button>
            </li>
        </ul>
        
        <div class="tab-content" id="myTabContent">
            <!-- Search Tab -->
            <div class="tab-pane fade show active" id="search" role="tabpanel" aria-labelledby="search-tab">
                <div class="row mb-4">
                    <div class="col">
                        <div class="input-group">
                            <input type="text" id="search-input" class="form-control" placeholder="Search conversations...">
                            <button class="btn btn-primary" id="search-button">Search</button>
                        </div>
                    </div>
                </div>
                
                <div class="row">
                    <div class="col-md-5">
                        <div id="search-results" class="list-group"></div>
                    </div>
                    <div class="col-md-7">
                        <div class="card">
                            <div class="card-header" id="conversation-title">Select a conversation</div>
                            <div class="card-body">
                                <div id="conversation-viewer">
                                    <p class="text-muted">Conversation content will appear here</p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            
            <!-- Analytics Tab -->
            <div class="tab-pane fade" id="analytics" role="tabpanel" aria-labelledby="analytics-tab">
                <div class="row mb-4">
                    <div class="col-md-6">
                        <div class="card">
                            <div class="card-header">Statistics</div>
                            <div class="card-body">
                                <div id="stats-container">Loading statistics...</div>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="card">
                            <div class="card-header">Topic Distribution</div>
                            <div class="card-body">
                                <canvas id="topics-chart"></canvas>
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="row">
                    <div class="col">
                        <div class="card">
                            <div class="card-header">Word Cloud</div>
                            <div class="card-body text-center">
                                <img id="wordcloud-img" src="" alt="Word Cloud">
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.2.3/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.7.1/dist/chart.min.js"></script>
    <script>
        // Global variables
        let topicsChart = null;
        
        // Load word cloud on analytics tab click
        document.getElementById('analytics-tab').addEventListener('click', function() {
            loadWordCloud();
            loadStats();
        });
        
        // Search functionality
        document.getElementById('search-button').addEventListener('click', performSearch);
        document.getElementById('search-input').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                performSearch();
            }
        });
        
        function performSearch() {
            const query = document.getElementById('search-input').value.trim();
            if (!query) return;
            
            fetch(`/search?q=${encodeURIComponent(query)}`)
                .then(response => response.json())
                .then(data => {
                    displaySearchResults(data.results);
                })
                .catch(error => console.error('Error searching:', error));
        }
        
        function displaySearchResults(results) {
            const resultsContainer = document.getElementById('search-results');
            resultsContainer.innerHTML = '';
            
            if (results.length === 0) {
                resultsContainer.innerHTML = '<p class="text-muted">No results found</p>';
                return;
            }
            
            results.forEach(result => {
                const resultItem = document.createElement('div');
                resultItem.classList.add('list-group-item', 'search-result');
                resultItem.innerHTML = `
                    <h5 class="mb-1">${result.title}</h5>
                    <p class="mb-1">${result.highlight}</p>
                    <small class="text-muted">Source: ${result.source}, ID: ${result.id}</small>
                `;
                
                resultItem.addEventListener('click', () => {
                    loadConversation(result.source, result.id);
                });
                
                resultsContainer.appendChild(resultItem);
            });
        }
        
        function loadConversation(source, id) {
            fetch(`/conversation/${source}/${id}`)
                .then(response => response.json())
                .then(data => {
                    document.getElementById('conversation-title').textContent = data.title;
                    document.getElementById('conversation-viewer').textContent = data.content;
                })
                .catch(error => console.error('Error loading conversation:', error));
        }
        
        function loadWordCloud() {
            fetch('/wordcloud')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('wordcloud-img').src = `data:image/png;base64,${data.wordcloud}`;
                })
                .catch(error => console.error('Error loading word cloud:', error));
        }
        
        function loadStats() {
            fetch('/stats')
                .then(response => response.json())
                .then(data => {
                    displayStats(data);
                    displayTopicsChart(data.topic_distribution);
                })
                .catch(error => console.error('Error loading stats:', error));
        }
        
        function displayStats(stats) {
            const statsContainer = document.getElementById('stats-container');
            statsContainer.innerHTML = `
                <p><strong>Total Conversations:</strong> ${stats.total_files + stats.total_dialogues}</p>
                <p><strong>Files Database Entries:</strong> ${stats.total_files}</p>
                <p><strong>Dialogue Database Entries:</strong> ${stats.total_dialogues}</p>
                <p><strong>Average Conversation Length:</strong> ${Math.round(stats.average_length)} characters</p>
            `;
        }
        
        function displayTopicsChart(topicDistribution) {
            const ctx = document.getElementById('topics-chart').getContext('2d');
            
            // If chart already exists, destroy it
            if (topicsChart) {
                topicsChart.destroy();
            }
            
            // Prepare data
            const labels = Object.keys(topicDistribution);
            const data = Object.values(topicDistribution);
            
            // Create chart
            topicsChart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'Topic Frequency',
                        data: data,
                        backgroundColor: 'rgba(54, 162, 235, 0.5)',
                        borderColor: 'rgba(54, 162, 235, 1)',
                        borderWidth: 1
                    }]
                },
                options: {
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    },
                    plugins: {
                        legend: {
                            display: false
                        }
                    }
                }
            });
        }
    </script>
</body>
</html>
    """)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
