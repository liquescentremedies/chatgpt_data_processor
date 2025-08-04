# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ChatGPT Data Processor is a Python-based toolkit for analyzing ChatGPT conversations with a focus on detecting neurodivergent patterns and traits. It provides a unified command-line interface for processing conversation data, analyzing patterns, and exporting results in various formats.

## Common Development Commands

### Main Application Commands
```bash
# Process single conversation file
python main.py process path/to/conversation.json

# Process directory of conversations recursively
python main.py process path/to/directory --recursive

# Analyze all patterns
python main.py analyze

# Analyze specific pattern type
python main.py analyze --pattern hyperfocus

# Analyze within date range
python main.py analyze --from-date 2025-01-01 --to-date 2025-03-19

# Export results as JSON (default)
python main.py export results.json

# Export results as CSV
python main.py export results.csv --format csv

# Export results as HTML report
python main.py export report.html --format html
```

### Development Environment Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Run tests (using pytest)
pytest

# Format code
black .

# Run linter
flake8

# Type checking
mypy
```

### Direct Component Usage
```bash
# Run processor directly
python core/pipeline/processor.py conversation.json --config config.ini
```

## Architecture Overview

### Core Structure
- **main.py**: Primary CLI entry point with argument parsing and command orchestration
- **core/**: Main business logic containing all processing components
  - **pipeline/processor.py**: Orchestrates the analysis pipeline (ChatGPTProcessor class)
  - **analyzer/pattern_analyzer.py**: Neurodivergent pattern detection and analysis
  - **utils.py**: Unified utilities (DatabaseManager, ConfigManager, logging setup)
  - **nlp_pipeline.py**: NLP processing with sentence transformers
  - **json_parser.py**: ChatGPT conversation parsing
  - **metadata_extractor.py**: Conversation metadata extraction
  - **database_schema.py**: Database schema definitions

### Key Components

#### ChatGPTProcessor (core/pipeline/processor.py)
Main orchestration class that coordinates:
- NLP analysis through SimplifiedNLPPipeline
- Pattern analysis through PatternAnalyzer
- Database operations through DatabaseManager
- Configuration management through ConfigManager

#### PatternAnalyzer (core/analyzer/pattern_analyzer.py)
Detects five types of neurodivergent patterns:
- **Hyperfocus**: Detail-oriented, intensive focus patterns
- **Executive Function**: Organization, planning, memory management
- **Special Interests**: Deep fascination and research patterns
- **Sensory Processing**: Sensitivity and environmental responses
- **Social Interaction**: Communication and interpretation patterns

Each pattern uses regex indicators, context windows, and frequency analysis.

#### Database Schema
SQLite database with `analysis_results` table storing:
- conversation_id, metadata (JSON), analysis (JSON), patterns (JSON)
- Created automatically with first processing

#### Configuration System
INI-based configuration with sections:
- **Database**: SQLite path and backup settings
- **Logging**: Log level and file configuration
- **Analysis**: NLP model settings and thresholds
- **Patterns**: Detection parameters and confidence thresholds
- **Export**: Output formats and directories
- **UI**: Web interface settings (Flask-based)

### Dependencies Architecture
- **NLP Stack**: sentence-transformers, transformers, torch, spacy, nltk
- **Data Processing**: pandas, numpy, scikit-learn
- **Visualization**: matplotlib, seaborn, plotly
- **Web Interface**: Flask, Jinja2
- **Development**: pytest, black, flake8, mypy
- **Jupyter Integration**: Full notebook support with nbformat, ipykernel

## Key Development Patterns

### CLI Command Structure
All commands follow the pattern: `python main.py <command> [arguments] [--options]`
- Commands are handled by separate functions in main.py
- Common arguments: `--config`, `--verbose`
- Configuration file defaults to `config.ini`

### Pattern Analysis Flow
1. Load conversation JSON data
2. Extract metadata (title, timestamp, message count, model)
3. Run NLP analysis (if nlp_pipeline available)
4. Analyze neurodivergent patterns using regex and context windows
5. Calculate pattern sequences and overall indicators
6. Generate personalized recommendations
7. Save results to SQLite database

### Error Handling Strategy
- Graceful degradation when optional components unavailable
- Comprehensive logging at INFO level by default
- Database operations use connection context managers
- File operations use safe_file_read/write utilities

### Export Capabilities
- **JSON**: Raw analysis results for further processing
- **CSV**: Spreadsheet-compatible format
- **HTML**: Rich reports with embedded visualizations using Jinja2 templates

This codebase is designed for analyzing personal conversation data to identify neurodivergent traits and provide helpful insights for self-understanding and accommodation strategies.