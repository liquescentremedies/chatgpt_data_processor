"""
Simple Jupyter notebook manager for logging ChatGPT data processing results.
"""

import nbformat
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell
from datetime import datetime
import json
from pathlib import Path
from typing import Dict, Any

class NotebookManager:
    def __init__(self, notebook_path: str = "analysis_log.ipynb"):
        self.notebook_path = notebook_path
        self.notebook = self._load_or_create_notebook()

    def _load_or_create_notebook(self):
        try:
            if Path(self.notebook_path).exists():
                with open(self.notebook_path, 'r', encoding='utf-8') as f:
                    return nbformat.read(f, as_version=4)
            else:
                nb = new_notebook()
                nb.cells.append(new_markdown_cell(
                    "# ChatGPT Data Processing Log\n"
                    "Automatic log of processing and analysis results."
                ))
                return nb
        except Exception as e:
            print(f"Error handling notebook: {e}")
            return new_notebook()

    def _save_notebook(self):
        with open(self.notebook_path, 'w', encoding='utf-8') as f:
            nbformat.write(self.notebook, f)

    def log_entry(self, title: str, data: Dict[str, Any], code: str = None):
        """Add a log entry to the notebook."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Add header
        self.notebook.cells.append(new_markdown_cell(
            f"## {title} - {timestamp}"
        ))

        # Add data as markdown
        self.notebook.cells.append(new_markdown_cell(
            f"```json\n{json.dumps(data, indent=2)}\n```"
        ))

        # Add code cell if provided
        if code:
            self.notebook.cells.append(new_code_cell(code))

        self._save_notebook()
