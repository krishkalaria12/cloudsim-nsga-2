"""
ProgressTracker.java equivalent for Python
Tracks and displays progress of long-running operations.

Author: Puneet Chandna (converted from Java)
Version: 1.0.0
Since: 2025-07-22
"""

import logging
import time
from typing import Optional

logger = logging.getLogger(__name__)


class ProgressTracker:
    """Tracks and displays progress of long-running operations."""

    def __init__(self):
        self.current_task = ""
        self.total_tasks = 0
        self.completed_tasks = 0
        self.current_scenario = ""
        self.current_algorithm = ""
        self.current_replication = 0
        self.start_time = time.time()

    def initialize_task(self, task: str, total: int):
        """Initialize a new task."""
        self.current_task = task
        self.total_tasks = total
        self.completed_tasks = 0
        self.start_time = time.time()
        logger.info("Initialized task: {} (total: {})".format(task, total))
        self.print_info("Starting task: {} with {} total operations".format(task, total))

    def increment_completed(self):
        """Increment completed tasks counter."""
        self.completed_tasks += 1

        # Log progress periodically
        if self.total_tasks > 0:
            progress = (self.completed_tasks / self.total_tasks) * 100
            if self.completed_tasks % max(1, self.total_tasks // 10) == 0 or self.completed_tasks == self.total_tasks:
                elapsed = time.time() - self.start_time
                rate = self.completed_tasks / elapsed if elapsed > 0 else 0
                eta = (self.total_tasks - self.completed_tasks) / rate if rate > 0 else 0

                logger.info("Progress: {:.1f}% ({}/{}), Rate: {:.1f}/sec, ETA: {:.1f}s".format(
                    progress, self.completed_tasks, self.total_tasks, rate, eta))

    def set_current_scenario(self, scenario: str):
        """Set current scenario."""
        self.current_scenario = scenario

    def set_current_algorithm(self, algorithm: str):
        """Set current algorithm."""
        self.current_algorithm = algorithm

    def set_current_replication(self, replication: int):
        """Set current replication."""
        self.current_replication = replication

    def print_info(self, message: str):
        """Print info message."""
        logger.info("[{}] {}".format(self._get_context(), message))

    def print_error(self, message: str):
        """Print error message."""
        logger.error("[{}] {}".format(self._get_context(), message))

    def print_warning(self, message: str):
        """Print warning message."""
        logger.warning("[{}] {}".format(self._get_context(), message))

    def _get_context(self) -> str:
        """Get current context string."""
        context_parts = []
        if self.current_scenario:
            context_parts.append("Scenario: {}".format(self.current_scenario))
        if self.current_algorithm:
            context_parts.append("Algorithm: {}".format(self.current_algorithm))
        if self.current_replication > 0:
            context_parts.append("Replication: {}".format(self.current_replication))

        return " | ".join(context_parts) if context_parts else "ProgressTracker"

    def get_progress_percentage(self) -> float:
        """Get current progress as percentage."""
        if self.total_tasks == 0:
            return 100.0
        return (self.completed_tasks / self.total_tasks) * 100.0

    def get_elapsed_time(self) -> float:
        """Get elapsed time in seconds."""
        return time.time() - self.start_time

    def get_eta(self) -> Optional[float]:
        """Get estimated time to completion in seconds."""
        if self.completed_tasks == 0:
            return None

        elapsed = self.get_elapsed_time()
        rate = self.completed_tasks / elapsed
        remaining = self.total_tasks - self.completed_tasks

        return remaining / rate if rate > 0 else None

    def reset(self):
        """Reset the progress tracker."""
        self.current_task = ""
        self.total_tasks = 0
        self.completed_tasks = 0
        self.current_scenario = ""
        self.current_algorithm = ""
        self.current_replication = 0
        self.start_time = time.time()

    def __str__(self):
        return ("ProgressTracker[task={}, progress={:.1f}%, elapsed={:.1f}s, eta={}]".format(
            self.current_task, self.get_progress_percentage(),
            self.get_elapsed_time(), self.get_eta()))