# Gemini Embedding Integration Guide

This guide will help you set up and use Google's Gemini embedding models with your ChatGPT Data Processor.

## Quick Setup

### 1. Install Dependencies
```bash
pip install google-generativeai
```

### 2. Get API Key
1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Create a new API key
3. Copy the key for the next step

### 3. Set Environment Variable
**Windows:**
```cmd
set GOOGLE_API_KEY=your_api_key_here
```

**Linux/Mac:**
```bash
export GOOGLE_API_KEY=your_api_key_here
```

**Or create a `.env` file:**
```
GOOGLE_API_KEY=your_api_key_here
```

### 4. Update Configuration
Edit `config.ini`:
```ini
[Analysis]
embedding_model = models/text-embedding-004
```

### 5. Test Setup
Run the setup script:
```bash
python setup_gemini.py
```

## Available Gemini Models

- `models/text-embedding-004` - Latest embedding model (recommended)
- `models/embedding-001` - Legacy embedding model

## Usage Examples

### Basic Usage
```python
from core.nlp_pipeline import SimplifiedNLPPipeline

# Initialize with Gemini embeddings
pipeline = SimplifiedNLPPipeline(embedding_model='models/text-embedding-004')

# Generate embeddings
text = "This is a test sentence."
embedding = pipeline.generate_embedding(text)
print(f"Embedding dimension: {len(embedding)}")
```

### Processing Conversations
```bash
# Process with Gemini embeddings
python main.py process conversation.json --config config.ini

# Analyze patterns
python main.py analyze --pattern all

# Export results
python main.py export results.json --format json
```

## Switching Between Models

You can easily switch between embedding providers by updating `config.ini`:

**For Gemini:**
```ini
embedding_model = models/text-embedding-004
```

**For Sentence Transformers:**
```ini
embedding_model = all-MiniLM-L6-v2
```

## Benefits of Gemini Embeddings

1. **Higher Quality**: Gemini's text-embedding-004 offers superior semantic understanding
2. **Multilingual**: Better support for non-English text
3. **Recent Training**: Trained on more recent data
4. **Optimized**: Designed for retrieval and semantic similarity tasks

## Performance Comparison

| Model | Dimension | Quality | Speed | Cost |
|-------|-----------|---------|-------|------|
| text-embedding-004 | 768 | High | Fast | API calls |
| all-MiniLM-L6-v2 | 384 | Medium | Very Fast | Local compute |
| all-mpnet-base-v2 | 768 | High | Medium | Local compute |

## Troubleshooting

### Common Issues

**API Key Error:**
```
GOOGLE_API_KEY environment variable not set
```
**Solution:** Set your API key as described above.

**Import Error:**
```
google.generativeai module not found
```
**Solution:** Install with `pip install google-generativeai`

**Network Error:**
```
Error generating embedding with gemini: [network error]
```
**Solution:** Check internet connection and API key validity.

### Getting Help

1. Run `python setup_gemini.py` for automated diagnostics
2. Check the logs in `chatgpt_processor.log`
3. Verify your API key at [Google AI Studio](https://aistudio.google.com/)

## Migration from Sentence Transformers

If you're switching from sentence-transformers to Gemini:

1. Update `config.ini` with the new model
2. No code changes needed - the system auto-detects the provider
3. Existing embeddings will continue to work
4. New analyses will use Gemini embeddings

## Cost Considerations

- Gemini embeddings are API-based and may incur costs
- Check [Google AI pricing](https://ai.google.dev/pricing) for current rates
- For large datasets, consider caching embeddings to reduce API calls
- Local models (sentence-transformers) have no API costs but require compute resources

## Next Steps

After setup, you can:
1. Process your ChatGPT conversations with improved embeddings
2. Get better pattern detection and clustering
3. Enjoy enhanced semantic similarity analysis
4. Export results with richer semantic understanding