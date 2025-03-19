"""
Core pipeline processor for ChatGPT Data Analysis.
Consolidates processing functionality into a single, configurable pipeline.
"""

import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
import json

from ..utils import setup_logging, DatabaseManager, ConfigManager

class ChatGPTProcessor:
    """Main processor class that orchestrates the analysis pipeline."""

    def __init__(self, config_path: str = "config.ini"):
        """
        Initialize the ChatGPT processor.

        Args:
            config_path: Path to configuration file
        """
        self.logger = setup_logging()
        self.config = ConfigManager(config_path)
        self.db = DatabaseManager(self.config.get_value("Database", "path", "chatgpt_data.db"))

        # Initialize processing components
        self._init_components()

    def _init_components(self):
        """Initialize processing pipeline components."""
        try:
            # Import optional components
            from ..nlp import SimplifiedNLPPipeline
            from ..analyzer import PatternAnalyzer

            # Initialize NLP pipeline with configured model
            self.nlp = SimplifiedNLPPipeline(
                embedding_model=self.config.get_value(
                    "Analysis",
                    "embedding_model",
                    "all-MiniLM-L6-v2"
                )
            )

            # Initialize pattern analyzer
            self.pattern_analyzer = PatternAnalyzer()

            self.logger.info("Successfully initialized all pipeline components")
        except ImportError as e:
            self.logger.warning(f"Some components could not be initialized: {e}")
            self.nlp = None
            self.pattern_analyzer = None

    def process_conversation(self, conversation_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a single conversation through the analysis pipeline.

        Args:
            conversation_data: Raw conversation data

        Returns:
            Dictionary containing analysis results
        """
        results = {
            "conversation_id": conversation_data.get("id", "unknown"),
            "analysis": {},
            "patterns": {},
            "metadata": {}
        }

        try:
            # Extract basic metadata
            results["metadata"] = self._extract_metadata(conversation_data)

            # Perform NLP analysis if available
            if self.nlp:
                results["analysis"] = self.nlp.analyze_conversation(conversation_data)

            # Analyze patterns if available
            if self.pattern_analyzer:
                results["patterns"] = self.pattern_analyzer.analyze_patterns(conversation_data)

            # Save results to database
            self._save_results(results)

            return results

        except Exception as e:
            self.logger.error(f"Error processing conversation: {e}")
            return results

    def process_file(self, file_path: str) -> Optional[List[Dict[str, Any]]]:
        """
        Process conversations from a file.

        Args:
            file_path: Path to conversation file

        Returns:
            List of processing results, or None if error
        """
        try:
            # Read and parse file
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Handle both single conversation and conversation list
            conversations = data if isinstance(data, list) else [data]

            # Process each conversation
            results = []
            for conv in conversations:
                result = self.process_conversation(conv)
                results.append(result)

            return results

        except Exception as e:
            self.logger.error(f"Error processing file {file_path}: {e}")
            return None

    def _extract_metadata(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract metadata from conversation.

        Args:
            conversation: Conversation data

        Returns:
            Dictionary of metadata
        """
        return {
            "title": conversation.get("title", "Untitled"),
            "timestamp": conversation.get("create_time", ""),
            "message_count": len(conversation.get("messages", [])),
            "model": conversation.get("model", {}).get("name", "unknown")
        }

    def _save_results(self, results: Dict[str, Any]):
        """
        Save analysis results to database.

        Args:
            results: Analysis results to save
        """
        try:
            # Create results table if it doesn't exist
            self.db.execute_script("""
                CREATE TABLE IF NOT EXISTS analysis_results (
                    id INTEGER PRIMARY KEY,
                    conversation_id TEXT NOT NULL,
                    metadata TEXT NOT NULL,
                    analysis TEXT,
                    patterns TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Insert results
            self.db.execute_query(
                """
                INSERT INTO analysis_results
                (conversation_id, metadata, analysis, patterns)
                VALUES (?, ?, ?, ?)
                """,
                (
                    results["conversation_id"],
                    json.dumps(results["metadata"]),
                    json.dumps(results["analysis"]),
                    json.dumps(results["patterns"])
                )
            )

        except Exception as e:
            self.logger.error(f"Error saving results to database: {e}")

def process_conversations(file_path: str, config_path: str = "config.ini") -> bool:
    """
    Convenience function to process conversations from a file.

    Args:
        file_path: Path to conversation file
        config_path: Path to configuration file

    Returns:
        True if processing successful, False otherwise
    """
    try:
        processor = ChatGPTProcessor(config_path)
        results = processor.process_file(file_path)
        return results is not None
    except Exception as e:
        logger = setup_logging()
        logger.error(f"Error in process_conversations: {e}")
        return False

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Process ChatGPT conversations")
    parser.add_argument("file_path", help="Path to conversation file")
    parser.add_argument("--config", default="config.ini", help="Path to config file")

    args = parser.parse_args()

    if process_conversations(args.file_path, args.config):
        print("Processing completed successfully")
    else:
        print("Processing failed")
