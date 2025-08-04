#!/usr/bin/env python3
"""
Main entry point for ChatGPT Data Processor.
Provides a unified interface for processing and analyzing ChatGPT conversations.
"""

import argparse
import logging
import sys
from pathlib import Path
from typing import Optional, List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from core.utils import setup_logging, ConfigManager
from core.pipeline.processor import ChatGPTProcessor

def setup_argparse() -> argparse.ArgumentParser:
    """Set up command line argument parsing."""
    parser = argparse.ArgumentParser(
        description="ChatGPT Data Processor - Analyze conversations with focus on neurodivergent patterns"
    )

    # Add subparsers for different commands
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # Process command
    process_parser = subparsers.add_parser(
        "process",
        help="Process ChatGPT conversation files"
    )
    process_parser.add_argument(
        "input_path",
        help="Path to conversation file or directory"
    )
    process_parser.add_argument(
        "--recursive",
        action="store_true",
        help="Process directories recursively"
    )

    # Analyze command
    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analyze processed conversations"
    )
    analyze_parser.add_argument(
        "--pattern",
        choices=["hyperfocus", "executive", "interests", "sensory", "social", "all"],
        default="all",
        help="Pattern type to analyze"
    )
    analyze_parser.add_argument(
        "--from-date",
        help="Analyze conversations from this date (YYYY-MM-DD)"
    )
    analyze_parser.add_argument(
        "--to-date",
        help="Analyze conversations to this date (YYYY-MM-DD)"
    )

    # Export command
    export_parser = subparsers.add_parser(
        "export",
        help="Export analysis results"
    )
    export_parser.add_argument(
        "output_path",
        help="Path to export results"
    )
    export_parser.add_argument(
        "--format",
        choices=["json", "csv", "html"],
        default="json",
        help="Export format"
    )

    # Common arguments
    for subparser in [process_parser, analyze_parser, export_parser]:
        subparser.add_argument(
            "--config",
            default="config.ini",
            help="Path to configuration file"
        )
        subparser.add_argument(
            "--verbose",
            action="store_true",
            help="Enable verbose logging"
        )

    return parser

def process_conversations(
    input_path: str,
    recursive: bool = False,
    config_path: str = "config.ini"
) -> bool:
    """
    Process ChatGPT conversation files.

    Args:
        input_path: Path to conversation file or directory
        recursive: Whether to process directories recursively
        config_path: Path to configuration file

    Returns:
        True if processing successful, False otherwise
    """
    try:
        processor = ChatGPTProcessor(config_path)
        path = Path(input_path)

        if path.is_file():
            # Process single file
            results = processor.process_file(str(path))
            return results is not None

        elif path.is_dir():
            # Process directory
            pattern = "**/*.json" if recursive else "*.json"
            success = True
            for file_path in path.glob(pattern):
                if not processor.process_file(str(file_path)):
                    success = False
            return success

        else:
            logging.error(f"Invalid input path: {input_path}")
            return False

    except Exception as e:
        logging.error(f"Error processing conversations: {e}")
        return False

def analyze_conversations(
    pattern_type: str = "all",
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    config_path: str = "config.ini"
) -> bool:
    """
    Analyze processed conversations.

    Args:
        pattern_type: Type of pattern to analyze
        from_date: Start date for analysis (YYYY-MM-DD)
        to_date: End date for analysis (YYYY-MM-DD)
        config_path: Path to configuration file

    Returns:
        True if analysis successful, False otherwise
    """
    try:
        processor = ChatGPTProcessor(config_path)

        # Build analysis query conditions
        conditions = []
        params = []

        if from_date:
            conditions.append("created_at >= ?")
            params.append(from_date)

        if to_date:
            conditions.append("created_at <= ?")
            params.append(to_date)

        if pattern_type != "all":
            conditions.append("pattern_type = ?")
            params.append(pattern_type)

        # Construct and execute query
        where_clause = " AND ".join(conditions) if conditions else "1"
        query = f"""
            SELECT * FROM analysis_results
            WHERE {where_clause}
            ORDER BY created_at DESC
        """

        results = processor.db.execute_query(query, tuple(params))
        if results:
            # Print analysis summary
            print(f"\nAnalysis Results ({len(results)} conversations):")
            for result in results:
                print(f"\nConversation: {result['conversation_id']}")
                print(f"Patterns detected: {result['patterns']}")
                print(f"Recommendations: {result['recommendations']}")
            return True
        else:
            print("No matching conversations found")
            return False

    except Exception as e:
        logging.error(f"Error analyzing conversations: {e}")
        return False

def export_results(
    output_path: str,
    export_format: str = "json",
    config_path: str = "config.ini"
) -> bool:
    """
    Export analysis results.

    Args:
        output_path: Path to export results
        export_format: Export format (json, csv, html)
        config_path: Path to configuration file

    Returns:
        True if export successful, False otherwise
    """
    try:
        processor = ChatGPTProcessor(config_path)

        # Get all results
        results = processor.db.execute_query(
            "SELECT * FROM analysis_results ORDER BY created_at DESC"
        )

        if not results:
            print("No results to export")
            return False

        # Export based on format
        path = Path(output_path)
        if export_format == "json":
            import json
            with path.open('w') as f:
                json.dump(results, f, indent=2)

        elif export_format == "csv":
            import csv
            with path.open('w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=results[0].keys())
                writer.writeheader()
                writer.writerows(results)

        elif export_format == "html":
            import json
            html_template = """
            <!DOCTYPE html>
            <html>
            <head>
                <title>ChatGPT Analysis Results</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 20px; }
                    .result { border: 1px solid #ddd; padding: 10px; margin: 10px 0; }
                    .patterns { color: #2c5282; }
                    .recommendations { color: #2b6cb0; }
                </style>
            </head>
            <body>
                <h1>ChatGPT Analysis Results</h1>
                {% for result in results %}
                <div class="result">
                    <h3>Conversation: {{ result.conversation_id }}</h3>
                    <div class="patterns">
                        <h4>Patterns Detected:</h4>
                        <p>{{ result.patterns }}</p>
                    </div>
                    <div class="recommendations">
                        <h4>Recommendations:</h4>
                        <p>{{ result.recommendations }}</p>
                    </div>
                </div>
                {% endfor %}
            </body>
            </html>
            """
            from jinja2 import Template
            template = Template(html_template)
            with path.open('w') as f:
                f.write(template.render(results=results))

        print(f"Results exported to {output_path}")
        return True

    except Exception as e:
        logging.error(f"Error exporting results: {e}")
        return False

def main():
    """Main entry point."""
    # Parse command line arguments
    parser = setup_argparse()
    args = parser.parse_args()

    # Set up logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logger = setup_logging(log_level)

    # Execute requested command
    success = False

    if args.command == "process":
        success = process_conversations(
            args.input_path,
            args.recursive,
            args.config
        )

    elif args.command == "analyze":
        success = analyze_conversations(
            args.pattern,
            args.from_date,
            args.to_date,
            args.config
        )

    elif args.command == "export":
        success = export_results(
            args.output_path,
            args.format,
            args.config
        )

    else:
        parser.print_help()
        return 1

    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
