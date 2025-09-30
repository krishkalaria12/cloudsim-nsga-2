"""
Run manager for organizing experiment outputs and directories.

Author: Puneet Chandna
Version: 1.0.0
Since: 2025-07-22
"""

import os
import logging
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)


class RunManager:
    """Manages experiment run directories and outputs."""

    _instance = None
    _base_results_dir = "results"
    _current_run_dir = None

    def __init__(self):
        self._ensure_base_directory()

    @classmethod
    def get_instance(cls):
        """Get singleton instance."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _ensure_base_directory(self):
        """Ensure base results directory exists."""
        os.makedirs(self._base_results_dir, exist_ok=True)

    def get_results_directory(self) -> str:
        """Get the base results directory."""
        return self._base_results_dir

    def get_current_run_directory(self) -> Optional[str]:
        """Get the current run directory."""
        return self._current_run_dir

    def create_run_directory(self, experiment_id: str) -> str:
        """Create a new run directory for the experiment."""
        run_dir = os.path.join(self._base_results_dir, experiment_id)
        os.makedirs(run_dir, exist_ok=True)
        self._current_run_dir = run_dir
        logger.info("Created run directory: {}".format(run_dir))
        return run_dir

    def get_subdirectory(self, subdir: str) -> str:
        """Get a subdirectory within the current run directory."""
        if self._current_run_dir:
            path = os.path.join(self._current_run_dir, subdir)
            os.makedirs(path, exist_ok=True)
            return path
        else:
            # Fallback to base directory
            path = os.path.join(self._base_results_dir, subdir)
            os.makedirs(path, exist_ok=True)
            return path