import sqlite3
import os
import shutil
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import requests
import json
import time
import numpy as np
from sklearn.manifold import TSNE  # Using TSNE instead of UMAP for dimensionality reduction

# Database paths
DB_PATH = "dialogueEXP2.db"
FILES_DB = "CHATGPT_files.db"

def get_conversations_from_db():
    """Extract conversations from the database"""
    conversations = []
    conversation_ids = []
    
    # Connect to dialogueEXP2.db
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Query based on actual database schema
        cursor.execute("SELECT id, user_ChatGPT_PAIR FROM dialogue")
        
        for row in cursor.fetchall():
            conversation_id, text = row
            if text and text.strip():
                conversations.append(text)
                conversation_ids.append(f"dialogue_{conversation_id}")
        
        conn.close()
        print(f"Extracted {len(conversations)} conversations from {DB_PATH}")
    except Exception as e:
        print(f"Error accessing {DB_PATH}: {e}")
    
    # Also get conversations from CHATGPT_files.db
    try:
        conn = sqlite3.connect(FILES_DB)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, filename, text_content FROM files")
        
        for row in cursor.fetchall():
            file_id, filename, text = row
            if text and text.strip():
                conversations.append(text)
                conversation_ids.append(f"file_{filename}")
        
        conn.close()
        print(f"Extracted additional conversations from {FILES_DB}")
    except Exception as e:
        print(f"Error accessing {FILES_DB}: {e}")
    
    return conversations, conversation_ids

# Hugging Face Inference API configuration
HF_API_KEY = ""  # Add your Hugging Face API key here
HF_API_URL = "https://api-inference.huggingface.co/models/"

# Model endpoints
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
SUMMARIZER_MODEL = "facebook/bart-large-cnn"
SENTIMENT_MODEL = "nlptown/bert-base-multilingual-uncased-sentiment"
NER_MODEL = "dbmdz/bert-large-cased-finetuned-conll03-english"

print("Setting up Hugging Face Inference API access...")

def query_huggingface_api(model_name, payload, api_key=HF_API_KEY, max_retries=3, retry_delay=1):
    """Send a request to the Hugging Face Inference API with retry logic"""
    headers = {"Authorization": f"Bearer {api_key}"}
    api_url = f"{HF_API_URL}{model_name}"
    
    for attempt in range(max_retries):
        try:
            response = requests.post(api_url, headers=headers, json=payload)
            
            # Check if the model is still loading
            if response.status_code == 503 and "loading" in response.text.lower():
                print(f"Model {model_name} is loading. Waiting {retry_delay} seconds...")
                time.sleep(retry_delay)
                retry_delay *= 2  # Exponential backoff
                continue
                
            # Check for other errors
            if response.status_code != 200:
                print(f"Error {response.status_code}: {response.text}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                return None
                
            return response.json()
            
        except Exception as e:
            print(f"Request error: {e}")
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                return None
    
    return None

# Test API connection
print("Testing Hugging Face API connection...")
test_result = query_huggingface_api(SENTIMENT_MODEL, {"inputs": "Hello world"})
if test_result:
    print("Hugging Face API connection successful!")
else:
    print("WARNING: Could not connect to Hugging Face API. Please check your API key and internet connection.")
    print("Continuing with limited functionality...")

# Extract conversations from database
print("Extracting conversations from database...")
conversation_texts, conversation_ids = get_conversations_from_db()
print(f"Found {len(conversation_texts)} conversations")

# Initialize lists for analysis results
conversation_embeddings = []
conversation_summaries = []
sentiment_results = []
named_entities = []

# Process each conversation
print("Processing conversations with Hugging Face Inference API...")
for i, text in enumerate(conversation_texts):
    if i % 5 == 0:  # Update more frequently since API calls might be slower
        print(f"Processing conversation {i+1}/{len(conversation_texts)}")
    
    # Truncate text for API calls if too long
    text_for_summary = text[:1024] if len(text) > 1024 else text  # Limit text length for summarization
    text_for_analysis = text[:512] if len(text) > 512 else text  # Limit text length for other analyses
    
    # Generate embeddings via API
    try:
        embedding_result = query_huggingface_api(EMBEDDING_MODEL, {"inputs": text})
        if embedding_result:
            conversation_embeddings.append(embedding_result)
        else:
            # Fallback: Use random vector as placeholder
            print(f"Warning: Using random embedding for conversation {i+1}")
            random_embedding = np.random.rand(384)  # MiniLM-L6-v2 has 384 dimensions
            conversation_embeddings.append(random_embedding)
    except Exception as e:
        print(f"Error generating embedding: {e}")
        random_embedding = np.random.rand(384)
        conversation_embeddings.append(random_embedding)
    
    # Add delay between API calls to avoid rate limiting
    time.sleep(0.5)
    
    # AI-Generated Summaries via API
    try:
        summary_result = query_huggingface_api(SUMMARIZER_MODEL, {
            "inputs": text_for_summary,
            "parameters": {"max_length": 150, "min_length": 50, "do_sample": False}
        })
        if summary_result and isinstance(summary_result, list) and len(summary_result) > 0:
            conversation_summaries.append(summary_result[0].get('summary_text', 'Summary unavailable'))
        else:
            # Fallback: Use first few sentences as summary
            fallback_summary = text_for_summary.split('. ')[0:2]
            conversation_summaries.append('. '.join(fallback_summary) + '.')
    except Exception as e:
        print(f"Error generating summary: {e}")
        fallback_summary = text_for_summary.split('. ')[0:2]
        conversation_summaries.append('. '.join(fallback_summary) + '.')
    
    # Add delay between API calls
    time.sleep(0.5)
    
    # Sentiment Analysis via API
    try:
        sentiment_result = query_huggingface_api(SENTIMENT_MODEL, {"inputs": text_for_analysis})
        if sentiment_result and isinstance(sentiment_result, list) and len(sentiment_result) > 0:
            sentiment_results.append(sentiment_result[0].get('label', 'Unknown'))
        else:
            sentiment_results.append("API Error")
    except Exception as e:
        print(f"Error analyzing sentiment: {e}")
        sentiment_results.append("Unknown")
    
    # Add delay between API calls
    time.sleep(0.5)
    
    # Named Entity Recognition via API
    try:
        ner_result = query_huggingface_api(NER_MODEL, {"inputs": text_for_analysis})
        if ner_result and isinstance(ner_result, list) and len(ner_result) > 0:
            # Extract entity words from the result
            entities = [entity.get('word', '') for entity in ner_result if 'word' in entity]
            named_entities.append(entities)
        else:
            named_entities.append([])
    except Exception as e:
        print(f"Error extracting entities: {e}")
        named_entities.append([])
        
    # Add delay between batches of API calls
    time.sleep(1.0)

# Create DataFrame with analysis results
print("Creating analysis dataframe...")
ai_analysis_df = pd.DataFrame({
    "ID": conversation_ids,
    "Summary": conversation_summaries,
    "Sentiment": sentiment_results,
    "Named Entities": named_entities
})

# Add embeddings to the DataFrame
embedding_df = pd.DataFrame(conversation_embeddings, index=conversation_ids)
for i in range(embedding_df.shape[1]):
    ai_analysis_df[f"embedding_{i}"] = embedding_df[i]

# Reduce dimensions for visualization using t-SNE instead of UMAP (lighter computation)
print("Reducing dimensions with t-SNE...")
embedding_array = np.array(conversation_embeddings)
# Handle potential NaN values
embedding_array = np.nan_to_num(embedding_array)
try:
    tsne = TSNE(n_components=2, random_state=42, perplexity=min(30, max(5, len(conversation_embeddings) // 10)))
    embedding_2d = tsne.fit_transform(embedding_array)
    
    # Simple clustering using KMeans from sklearn instead of HDBSCAN
    from sklearn.cluster import KMeans
    print("Clustering conversations with KMeans...")
    n_clusters = min(max(2, len(conversation_embeddings) // 10), 10)  # Between 2 and 10 clusters
    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
    clusters = kmeans.fit_predict(embedding_2d)
except Exception as e:
    print(f"Error in dimensionality reduction or clustering: {e}")
    # Fallback: Create random 2D points and assign random clusters
    embedding_2d = np.random.rand(len(conversation_embeddings), 2)
    clusters = np.random.randint(0, 5, len(conversation_embeddings))
ai_analysis_df['Cluster'] = clusters

# Save AI-powered analysis to CSV
ai_analysis_folder = "./ai_analysis"
os.makedirs(ai_analysis_folder, exist_ok=True)
ai_analysis_csv_path = os.path.join(ai_analysis_folder, "AI_Conversation_Insights.csv")
ai_analysis_df.to_csv(ai_analysis_csv_path, index=False)
print(f"Saved analysis results to {ai_analysis_csv_path}")

# Visualize Clusters
print("Generating visualization...")
plt.figure(figsize=(10, 6))
sns.scatterplot(x=embedding_2d[:, 0], y=embedding_2d[:, 1], hue=clusters, palette='viridis', legend='full')
plt.xlabel("UMAP Component 1")
plt.ylabel("UMAP Component 2")
plt.title("AI-Powered Conversation Clusters from Database")
plt.savefig(os.path.join(ai_analysis_folder, 'conversation_clusters.png'))

# Create a zip file with AI analysis
ai_zip_file_path = "./ai_analysis.zip"
shutil.make_archive(ai_zip_file_path.replace(".zip", ""), 'zip', ai_analysis_folder)
print(f"Created zip archive at {ai_zip_file_path}")

# Try to display dataframe if tools module is available
try:
    import tools
    tools.display_dataframe_to_user(name="AI-Powered Conversation Insights", dataframe=ai_analysis_df)
except ImportError:
    print("DataFrame preview:")
    print(ai_analysis_df[["ID", "Summary", "Sentiment", "Cluster"]].head())

print("Analysis complete!")
