#!/usr/bin/env python3
"""
Setup script for Google Gemini embedding integration.
This script helps you configure and test the Gemini embedding model.
"""

import os
import sys
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed."""
    print("Checking dependencies...")
    
    try:
        import google.generativeai as genai
        print("V google-generativeai is installed")
        return True
    except ImportError:
        print("X google-generativeai is not installed")
        print("Install with: pip install google-generativeai")
        return False

def setup_api_key():
    """Help user set up their Google API key."""
    print("\nSetting up Google API Key...")
    
    # Check if API key is already set
    api_key = os.getenv('GOOGLE_API_KEY')
    if api_key:
        print("V GOOGLE_API_KEY environment variable is already set")
        return True
    
    print("\nTo use Gemini embeddings, you need a Google API key.")
    print("1. Go to https://aistudio.google.com/app/apikey")
    print("2. Create a new API key")
    print("3. Set the environment variable:")
    print("   Windows: set GOOGLE_API_KEY=your_api_key_here")
    print("   Linux/Mac: export GOOGLE_API_KEY=your_api_key_here")
    print("\nOr create a .env file in this directory with:")
    print("GOOGLE_API_KEY=your_api_key_here")
    
    return False

def test_embedding():
    """Test the Gemini embedding functionality."""
    print("\nTesting Gemini embeddings...")
    
    try:
        from core.nlp_pipeline import SimplifiedNLPPipeline
        
        # Initialize with Gemini model
        pipeline = SimplifiedNLPPipeline(embedding_model='models/text-embedding-004')
        
        # Test embedding generation
        test_text = "This is a test sentence for embedding generation."
        embedding = pipeline.generate_embedding(test_text)
        
        if embedding:
            print(f"V Successfully generated embedding of dimension {len(embedding)}")
            print(f"First 5 values: {embedding[:5]}")
            return True
        else:
            print("X Failed to generate embedding")
            return False
            
    except Exception as e:
        print(f"X Error testing embeddings: {e}")
        return False

def create_env_file():
    """Create a .env file template."""
    env_path = Path(".env")
    if not env_path.exists():
        with open(env_path, 'w') as f:
            f.write("# Google API Key for Gemini embeddings\n")
            f.write("# Get your key from: https://aistudio.google.com/app/apikey\n")
            f.write("GOOGLE_API_KEY=your_api_key_here\n")
        print(f"V Created .env template file: {env_path}")
    else:
        print("V .env file already exists")

def load_env_file():
    """Load environment variables from .env file."""
    env_path = Path(".env")
    if env_path.exists():
        try:
            with open(env_path, 'r') as f:
                for line in f:
                    if line.strip() and not line.startswith('#'):
                        key, value = line.strip().split('=', 1)
                        os.environ[key] = value
            print("V Loaded environment variables from .env file")
        except Exception as e:
            print(f"X Error loading .env file: {e}")

def main():
    """Main setup function."""
    print("Google Gemini Embedding Setup")
    print("=" * 40)
    
    # Check dependencies
    if not check_dependencies():
        print("\nPlease install the required dependencies and run this script again.")
        return 1
    
    # Load .env file if it exists
    load_env_file()
    
    # Check API key setup
    if not setup_api_key():
        create_env_file()
        print("\nPlease set up your API key and run this script again to test.")
        return 1
    
    # Test embedding functionality
    if test_embedding():
        print("\nV Gemini embeddings are working correctly!")
        print("\nYou can now use the following embedding models:")
        print("- models/text-embedding-004 (latest)")
        print("- models/embedding-001 (legacy)")
        print("\nUpdate your config.ini file to use: embedding_model = models/text-embedding-004")
    else:
        print("\nX There was an issue with the embedding setup.")
        print("Please check your API key and internet connection.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())