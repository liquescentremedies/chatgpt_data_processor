# ChatGPT Conversation Dashboard

A web-based dashboard for exploring and analyzing your ChatGPT conversation data stored in SQLite databases.

## Features

- **Powerful Search**: Search through all your ChatGPT conversations across both database files
- **Conversation Viewer**: Read full conversations with a clean, user-friendly interface
- **Data Analytics**: 
  - Visual word cloud showing the most common terms in your conversations
  - Topic distribution chart based on conversation topics
  - Statistics about your conversation history

## How to Use

1. **Start the Dashboard**:
   ```
   python chatgpt_dashboard.py
   ```

2. **Access the Dashboard**:
   Open your web browser and go to: http://localhost:5000

3. **Search for Content**:
   - Enter keywords in the search box
   - Click on search results to view the full conversation
   - Search results include highlighted matches

4. **View Analytics**:
   - Click on the "Analytics" tab
   - See conversation statistics
   - Explore the word cloud of most common terms
   - Review the topic distribution chart

## Technical Details

This dashboard connects to two SQLite databases:
- `CHATGPT_files.db`: Contains text files from conversations
- `dialogueEXP2.db`: Contains dialogue exchanges

## Requirements

- Python 3.x
- Flask
- Pandas
- Matplotlib
- Wordcloud
- Bootstrap (loaded via CDN)
- Chart.js (loaded via CDN)

## Future Enhancements

Possible enhancements for this dashboard:
- Export functionality to download conversations
- Topic clustering using NLP techniques
- Sentiment analysis of conversations
- Timeline visualization of conversation history
- Custom tagging system for conversations
