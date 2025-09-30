"""
Performance monitoring utilities.

Author: Puneet Chandna
Version: 1.0.0
Since: 2025-07-22
"""

import time
import logging

logger = logging.getLogger(__name__)


class PerformanceMetrics:
    """Container for performance metrics."""

    def __init__(self):
        self.execution_time_millis = 0.0

    def get_execution_time_millis(self) -> float:
        """Get execution time in milliseconds."""
        return self.execution_time_millis


class PerformanceMonitor:
    """Monitors performance during experiment execution."""

    def __init__(self):
        self.start_time = 0.0

    def start_monitoring(self):
        """Start performance monitoring."""
        self.start_time = time.time() * 1000  # Convert to milliseconds
        logger.debug("Started performance monitoring")

    def stop_monitoring(self) -> PerformanceMetrics:
        """Stop performance monitoring and return metrics."""
        end_time = time.time() * 1000
        metrics = PerformanceMetrics()
        metrics.execution_time_millis = end_time - self.start_time
        logger.debug("Stopped performance monitoring: {:.2f} ms".format(metrics.execution_time_millis))
        return metrics