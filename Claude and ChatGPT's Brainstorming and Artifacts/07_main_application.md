# Main Application for ChatGPT Data Processor

This file contains the code for the main application that integrates all the components extracted from the brainstorming files. The application provides a comprehensive toolkit for processing and analyzing ChatGPT conversation data with a focus on neurodivergent patterns.

## ChatGPTDataProcessor Class

```python
#!/usr/bin/env python3
"""
Main Application for ChatGPT Data Processor

This module provides a comprehensive toolkit for processing and analyzing ChatGPT conversation data,
with a focus on identifying neurodivergent-relevant patterns and insights.
"""

import os
import json
import logging
import argparse
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import pandas as pd
import sqlite3


class ChatGPTDataProcessor:
    """Main application for processing ChatGPT conversation data."""
    
    def __init__(self, config_path: Optional[str] = None, log_level=logging.INFO):
        """
        Initialize the ChatGPT data processor.
        
        Args:
            config_path: Path to configuration file
            log_level: Logging level
        """
        # Set up logging
        self.logger = logging.getLogger("chatgpt_data_processor")
        self.logger.setLevel(log_level)
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        
        # Load configuration
        self.config = self._load_config(config_path)
        
        # Initialize components
        self._init_components()
    
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """Load configuration from file or use defaults."""
        default_config = {
            'input_dir': 'input',
            'output_dir': 'output',
            'database_path': 'chatgpt_data.db',
            'embedding_model': 'all-MiniLM-L6-v2',
            'cache_dir': 'cache',
            'visualization_dir': 'visualizations',
            'clustering_dir': 'clustering_results',
            'export_formats': ['json', 'csv', 'markdown'],
            'neurodivergent_focus': True
        }
        
        if config_path and os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                
                # Merge with defaults
                config = {**default_config, **user_config}
                self.logger.info(f"Loaded configuration from {config_path}")
                return config
            except Exception as e:
                self.logger.error(f"Error loading configuration: {e}")
        
        self.logger.info("Using default configuration")
        return default_config
    
    def _init_components(self):
        """Initialize all components."""
        try:
            # Create necessary directories
            os.makedirs(self.config['input_dir'], exist_ok=True)
            os.makedirs(self.config['output_dir'], exist_ok=True)
            os.makedirs(self.config['cache_dir'], exist_ok=True)
            os.makedirs(self.config['visualization_dir'], exist_ok=True)
            os.makedirs(self.config['clustering_dir'], exist_ok=True)
            
            # Import components
            from json_parser import ChatGPTJSONParser
            from metadata_extractor import MetadataExtractor
            from nlp_pipeline import EnhancedNLPPipeline
            from database_schema import DatabaseSchema
            from visualization_tools import DataVisualizer
            from embedding_clustering import EmbeddingGenerator, ConversationClusterer
            
            # Initialize components
            self.parser = ChatGPTJSONParser(log_level=self.logger.level)
            self.metadata_extractor = MetadataExtractor(log_level=self.logger.level)
            self.nlp_pipeline = EnhancedNLPPipeline(log_level=self.logger.level)
            self.database = DatabaseSchema(self.config['database_path'], log_level=self.logger.level)
            self.visualizer = DataVisualizer(output_dir=self.config['visualization_dir'], log_level=self.logger.level)
            self.embedding_generator = EmbeddingGenerator(
                model_name=self.config['embedding_model'],
                cache_dir=self.config['cache_dir'],
                log_level=self.logger.level
            )
            self.clusterer = ConversationClusterer(
                output_dir=self.config['clustering_dir'],
                log_level=self.logger.level
            )
            
            self.logger.info("All components initialized successfully")
            
        except ImportError as e:
            self.logger.error(f"Error importing components: {e}")
            self.logger.error("Make sure all required packages are installed")
            raise
        except Exception as e:
            self.logger.error(f"Error initializing components: {e}")
            raise
    
    def process_file(self, file_path: str) -> Dict[str, Any]:
        """
        Process a single ChatGPT conversation JSON file.
        
        Args:
            file_path: Path to the JSON file
            
        Returns:
            Dictionary with processing results
        """
        try:
            self.logger.info(f"Processing file: {file_path}")
            
            # Parse JSON file
            conversation = self.parser.parse_file(file_path)
            if not conversation:
                self.logger.error(f"Failed to parse file: {file_path}")
                return {}
            
            # Extract metadata
            metadata = self.metadata_extractor.extract_metadata(conversation)
            conversation['metadata'] = metadata
            
            # Process with NLP pipeline
            nlp_results = self.nlp_pipeline.analyze_conversation(conversation)
            conversation['nlp_results'] = nlp_results
            
            # Generate embeddings
            conversation = self.embedding_generator.generate_embeddings(conversation)
            
            # Store in database
            self.database.store_conversation(conversation)
            
            # Create visualizations
            self.visualizer.create_conversation_summary(conversation)
            self.visualizer.create_wordcloud(conversation)
            self.visualizer.create_cognitive_profile(conversation)
            
            # Cluster messages within the conversation
            message_clusters = self.clusterer.cluster_messages(conversation)
            conversation['message_clusters'] = message_clusters
            
            self.logger.info(f"Successfully processed file: {file_path}")
            return conversation
            
        except Exception as e:
            self.logger.error(f"Error processing file {file_path}: {e}")
            return {}
    
    def process_directory(self, directory_path: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Process all JSON files in a directory.
        
        Args:
            directory_path: Path to directory containing JSON files
            
        Returns:
            List of processed conversations
        """
        dir_path = directory_path or self.config['input_dir']
        
        try:
            if not os.path.isdir(dir_path):
                self.logger.error(f"Directory not found: {dir_path}")
                return []
            
            self.logger.info(f"Processing directory: {dir_path}")
            
            # Find all JSON files
            json_files = [os.path.join(dir_path, f) for f in os.listdir(dir_path) if f.endswith('.json')]
            
            if not json_files:
                self.logger.warning(f"No JSON files found in {dir_path}")
                return []
            
            # Process each file
            conversations = []
            for file_path in json_files:
                conversation = self.process_file(file_path)
                if conversation:
                    conversations.append(conversation)
            
            # Perform clustering if multiple conversations
            if len(conversations) > 1:
                clustering_results = self.clusterer.cluster_conversations(conversations)
                
                # Save clustering results
                output_path = os.path.join(self.config['output_dir'], 'clustering_results.json')
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(clustering_results, f, indent=2)
            
            self.logger.info(f"Successfully processed {len(conversations)} files from {dir_path}")
            return conversations
            
        except Exception as e:
            self.logger.error(f"Error processing directory {dir_path}: {e}")
            return []
    
    def export_results(self, conversations: List[Dict[str, Any]], formats: Optional[List[str]] = None) -> Dict[str, List[str]]:
        """
        Export processing results in various formats.
        
        Args:
            conversations: List of processed conversations
            formats: List of export formats ('json', 'csv', 'markdown', 'sqlite')
            
        Returns:
            Dictionary mapping formats to lists of output files
        """
        export_formats = formats or self.config['export_formats']
        output_dir = self.config['output_dir']
        
        results = {fmt: [] for fmt in export_formats}
        
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # Export each format
            if 'json' in export_formats:
                # Export full data as JSON
                json_path = os.path.join(output_dir, f'conversations_{timestamp}.json')
                with open(json_path, 'w', encoding='utf-8') as f:
                    # Remove large embedding data for export
                    export_data = []
                    for conv in conversations:
                        conv_copy = conv.copy()
                        if 'embeddings' in conv_copy:
                            del conv_copy['embeddings']
                        export_data.append(conv_copy)
                    
                    json.dump(export_data, f, indent=2)
                
                results['json'].append(json_path)
                self.logger.info(f"Exported JSON to {json_path}")
            
            if 'csv' in export_formats:
                # Export metadata as CSV
                csv_path = os.path.join(output_dir, f'conversation_metadata_{timestamp}.csv')
                
                # Extract metadata for CSV
                csv_data = []
                for conv in conversations:
                    row = {
                        'id': conv.get('id', ''),
                        'title': conv.get('title', ''),
                        'create_time': conv.get('create_time', ''),
                        'model': conv.get('model', ''),
                        'message_count': len(conv.get('messages', [])),
                        'word_count': len(conv.get('full_text', '').split())
                    }
                    
                    # Add metadata fields
                    metadata = conv.get('metadata', {})
                    for category, values in metadata.items():
                        if isinstance(values, dict):
                            for key, value in values.items():
                                if isinstance(value, (int, float, str, bool)):
                                    row[f'{category}_{key}'] = value
                    
                    csv_data.append(row)
                
                # Convert to DataFrame and save
                if csv_data:
                    df = pd.DataFrame(csv_data)
                    df.to_csv(csv_path, index=False)
                    results['csv'].append(csv_path)
                    self.logger.info(f"Exported CSV to {csv_path}")
            
            if 'markdown' in export_formats:
                # Export conversations as Markdown
                md_dir = os.path.join(output_dir, f'markdown_{timestamp}')
                os.makedirs(md_dir, exist_ok=True)
                
                for conv in conversations:
                    conv_id = conv.get('id', '')
                    if not conv_id:
                        continue
                    
                    md_path = os.path.join(md_dir, f"{conv_id}.md")
                    if self.parser.export_to_markdown(conv, md_path):
                        results['markdown'].append(md_path)
                
                self.logger.info(f"Exported Markdown files to {md_dir}")
            
            if 'sqlite' in export_formats:
                # Database is already updated during processing
                results['sqlite'].append(self.config['database_path'])
                self.logger.info(f"Data stored in SQLite database: {self.config['database_path']}")
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error exporting results: {e}")
            return results
    
    def generate_report(self, conversations: List[Dict[str, Any]]) -> str:
        """
        Generate a summary report of the processed conversations.
        
        Args:
            conversations: List of processed conversations
            
        Returns:
            Path to the generated report file
        """
        output_dir = self.config['output_dir']
        
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            report_path = os.path.join(output_dir, f'report_{timestamp}.md')
            
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(f"# ChatGPT Data Processing Report\n\n")
                f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                # Summary statistics
                f.write(f"## Summary Statistics\n\n")
                f.write(f"- **Total Conversations:** {len(conversations)}\n")
                
                total_messages = sum(len(conv.get('messages', [])) for conv in conversations)
                f.write(f"- **Total Messages:** {total_messages}\n")
                
                user_messages = sum(sum(1 for msg in conv.get('messages', []) if msg.get('role') == 'user') for conv in conversations)
                assistant_messages = sum(sum(1 for msg in conv.get('messages', []) if msg.get('role') == 'assistant') for conv in conversations)
                f.write(f"- **User Messages:** {user_messages}\n")
                f.write(f"- **Assistant Messages:** {assistant_messages}\n")
                
                # Model distribution
                models = {}
                for conv in conversations:
                    model = conv.get('model', 'unknown')
                    models[model] = models.get(model, 0) + 1
                
                f.write(f"\n### Model Distribution\n\n")
                for model, count in models.items():
                    f.write(f"- **{model}:** {count} conversations\n")
                
                # Conversation list
                f.write(f"\n## Conversations\n\n")
                for i, conv in enumerate(conversations):
                    title = conv.get('title', 'Untitled')
                    create_time = conv.get('create_time', '').split('T')[0]
                    message_count = len(conv.get('messages', []))
                    
                    f.write(f"### {i+1}. {title}\n\n")
                    f.write(f"- **ID:** {conv.get('id', '')}\n")
                    f.write(f"- **Date:** {create_time}\n")
                    f.write(f"- **Model:** {conv.get('model', 'unknown')}\n")
                    f.write(f"- **Messages:** {message_count}\n")
                    
                    # Add complexity metrics if available
                    metadata = conv.get('metadata', {})
                    complexity = metadata.get('complexity_metrics', {})
                    if complexity:
                        f.write(f"- **Complexity Score:** {complexity.get('complexity_score', 0):.2f}\n")
                    
                    # Add cognitive markers if available
                    cognitive = metadata.get('cognitive_markers', {})
                    if cognitive:
                        f.write(f"\n#### Cognitive Patterns\n\n")
                        for key, value in cognitive.items():
                            if not key.endswith('_score'):
                                f.write(f"- **{key.replace('_', ' ').title()}:** {value:.2f}\n")
                    
                    f.write("\n")
                
                # Include visualizations
                f.write(f"\n## Visualizations\n\n")
                f.write(f"Visualizations are available in the `{self.config['visualization_dir']}` directory.\n\n")
                
                # Include clustering results
                f.write(f"\n## Clustering Results\n\n")
                f.write(f"Clustering visualizations are available in the `{self.config['clustering_dir']}` directory.\n\n")
                
                # Neurodivergent insights
                if self.config['neurodivergent_focus']:
                    f.write(f"\n## Neurodivergent Insights\n\n")
                    
                    # Extract special interests
                    special_interests = []
                    for conv in conversations:
                        metadata = conv.get('metadata', {})
                        interests = metadata.get('special_interests', [])
                        special_interests.extend(interests)
                    
                    if special_interests:
                        f.write(f"### Potential Special Interests\n\n")
                        for interest in special_interests[:10]:  # Show top 10
                            f.write(f"- **{interest.get('name', '')}**\n")
                            f.write(f"  - Context: \"{interest.get('context', '')}\"\n\n")
                    
                    # Extract executive function patterns
                    f.write(f"### Executive Function Patterns\n\n")
                    exec_func_scores = {
                        'planning': [],
                        'time_management': [],
                        'task_initiation': [],
                        'working_memory': [],
                        'organization': [],
                        'prioritization': [],
                        'task_switching': []
                    }
                    
                    for conv in conversations:
                        metadata = conv.get('metadata', {})
                        exec_func = metadata.get('executive_function', {})
                        
                        for key in exec_func_scores:
                            if key in exec_func:
                                exec_func_scores[key].append(exec_func[key])
                    
                    for key, values in exec_func_scores.items():
                        if values:
                            avg = sum(values) / len(values)
                            f.write(f"- **{key.replace('_', ' ').title()}:** {avg:.2f}\n")
            
            self.logger.info(f"Generated report at {report_path}")
            return report_path
            
        except Exception as e:
            self.logger.error(f"Error generating report: {e}")
            return ""
    
    def run(self, input_path: Optional[str] = None, export_formats: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Run the full processing pipeline.
        
        Args:
            input_path: Path to input file or directory
            export_formats: List of export formats
            
        Returns:
            Dictionary with processing results
        """
        try:
            # Determine input type
            if input_path:
                if os.path.isfile(input_path):
                    self.logger.info(f"Processing single file: {input_path}")
                    conversations = [self.process_file(input_path)]
                elif os.path.isdir(input_path):
                    self.logger.info(f"Processing directory: {input_path}")
                    conversations = self.process_directory(input_path)
                else:
                    self.logger.error(f"Input path not found: {input_path}")
                    return {'success': False, 'error': 'Input path not found'}
            else:
                # Use default input directory
                self.logger.info(f"Processing default input directory: {self.config['input_dir']}")
                conversations = self.process_directory()
            
            # Filter out empty results
            conversations = [conv for conv in conversations if conv]
            
            if not conversations:
                self.logger.warning("No conversations were successfully processed")
                return {'success': False, 'error': 'No conversations processed'}
            
            # Export results
            export_results = self.export_results(conversations, formats=export_formats)
            
            # Generate report
            report_path = self.generate_report(conversations)
            
            return {
                'success': True,
                'conversations_processed': len(conversations),
                'export_results': export_results,
                'report_path': report_path
            }
            
        except Exception as e:
            self.logger.error(f"Error running processing pipeline: {e}")
            return {'success': False, 'error': str(e)}
```

## Command Line Interface

```python
def main():
    """Command line interface for the ChatGPT Data Processor."""
    parser = argparse.ArgumentParser(description='Process ChatGPT conversation data.')
    parser.add_argument('--input', '-i', help='Path to input file or directory')
    parser.add_argument('--config', '-c', help='Path to configuration file')
    parser.add_argument('--output', '-o', help='Output directory')
    parser.add_argument('--formats', '-f', nargs='+', choices=['json', 'csv', 'markdown', 'sqlite'],
                        help='Export formats')
    parser.add_argument('--verbose', '-v', action='store_true', help='Enable verbose logging')
    
    args = parser.parse_args()
    
    # Set up logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create processor
    processor = ChatGPTDataProcessor(config_path=args.config, log_level=log_level)
    
    # Override output directory if specified
    if args.output:
        processor.config['output_dir'] = args.output
        os.makedirs(args.output, exist_ok=True)
    
    # Run processor
    result = processor.run(input_path=args.input, export_formats=args.formats)
    
    if result['success']:
        print(f"Successfully processed {result['conversations_processed']} conversations")
        print(f"Report generated at: {result['report_path']}")
        
        for fmt, files in result['export_results'].items():
            if files:
                print(f"Exported {fmt} files:")
                for file in files:
                    print(f"  - {file}")
    else:
        print(f"Error: {result.get('error', 'Unknown error')}")
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())
```

## Configuration File Example

```json
{
    "input_dir": "input",
    "output_dir": "output",
    "database_path": "chatgpt_data.db",
    "embedding_model": "all-MiniLM-L6-v2",
    "cache_dir": "cache",
    "visualization_dir": "visualizations",
    "clustering_dir": "clustering_results",
    "export_formats": ["json", "csv", "markdown", "sqlite"],
    "neurodivergent_focus": true
}
```

## Usage Examples

```bash
# Process all JSON files in the default input directory
python chatgpt_data_processor.py

# Process a specific JSON file
python chatgpt_data_processor.py --input /path/to/conversation.json

# Process a directory with custom output formats
python chatgpt_data_processor.py --input /path/to/conversations --formats json markdown

# Use a custom configuration file
python chatgpt_data_processor.py --config config.json --verbose

# Specify a custom output directory
python chatgpt_data_processor.py --input /path/to/conversations --output /path/to/results
```
