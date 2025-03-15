# ChatGPT Database Tools

A collection of tools to explore, search, analyze, and summarize your ChatGPT conversations stored in SQLite databases. This toolkit lets you extract insights and find information from your conversation history.

## Available Tools

This toolkit provides several ways to work with your conversation databases, ranging from simple to advanced:

### No-Dependencies Tools

These tools work with just the Python standard library - no external packages needed:

#### 1. Simple Explorer
```
python simple_chatgpt_explorer.py            # Terminal interface
python simple_chatgpt_explorer.py --serve    # Web interface
```
A lightweight search tool to browse through conversations in both databases. Provides both a command-line interface and a simple web server.

#### 2. Full-Text Indexer (New!)
```
python chatgpt_full_text_indexer.py          # Create index & interactive search
python chatgpt_full_text_indexer.py --search "machine learning"  # Search for term
python chatgpt_full_text_indexer.py --rebuild  # Rebuild index
```
Creates a powerful full-text search index using SQLite's FTS5 extension for lightning-fast searches. Supports advanced search syntax (prefix searches, proximity searches, etc.).

#### 3. Conversation Summarizer
```
python chatgpt_summarizer.py                # Generate summaries (text format)
python chatgpt_summarizer.py --export html  # Generate HTML report
```
Generates concise summaries of all conversations and supports multiple export formats (TXT, HTML, CSV, JSON).

### Advanced Tools (Require Dependencies)

These tools offer advanced visualizations and analytics but require additional Python packages:

#### 4. Web Dashboard
```
python chatgpt_dashboard.py
```
An interactive web dashboard with search, visualization, and analytics features.
*Requires:* Flask, pandas, matplotlib, wordcloud

#### 5. Data Analyzer
```
python chatgpt_data_analyzer.py
```
Generate in-depth analysis and visualizations of your conversation patterns.
*Requires:* pandas, matplotlib, numpy, wordcloud, nltk

## Getting Started

These tools work with two existing SQLite databases:
- `CHATGPT_files.db`: Contains text files from conversations
- `dialogueEXP2.db`: Contains dialogue exchanges

To begin, try the no-dependency tools first:

```bash
# Quick searching
python simple_chatgpt_explorer.py

# Full-text indexing (much faster searches)
python chatgpt_full_text_indexer.py

# Generate conversation summaries
python chatgpt_summarizer.py --export html
```

## Full-Text Search Features

The full-text indexer provides powerful search capabilities:

- **Basic searches**: Find words or phrases in your conversations
- **Boolean operators**: Use AND, OR, NOT for complex queries
- **Prefix searches**: Find words starting with a pattern (word*)
- **Proximity searches**: Find words near each other (NEAR)
- **Highlighting**: Matching terms are highlighted in results
- **Ranking**: Results are sorted by relevance

Examples:
```
# Search for conversations about machine learning
python chatgpt_full_text_indexer.py --search "machine learning"

# Find Python OR JavaScript discussions
python chatgpt_full_text_indexer.py --search "python OR javascript"

# Find AI discussions NOT related to Python
python chatgpt_full_text_indexer.py --search "ai NOT python"

# Find weather near forecast
python chatgpt_full_text_indexer.py --search "NEAR(weather,forecast)"
```

## Troubleshooting

If you encounter issues with the advanced tools, try:

1. Install the required dependencies:
   ```
   pip install flask pandas matplotlib wordcloud nltk
   ```

2. If you still have issues, use the no-dependency tools which work with just the Python standard library.

3. For `chatgpt_summarizer.py`, the NLTK dependency is optional - if not available, it will use a simpler summarization method.

## Future Enhancements

Possible future enhancements for this toolkit:
- Topic modeling to categorize conversations
- Sentiment analysis to track emotional tone
- Timeline visualization of conversation history
- Conversation export as PDF or ebook formats
