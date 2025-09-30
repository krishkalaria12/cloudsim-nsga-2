"""
ConvergenceAnalyzer.java equivalent for Python
Analyzes convergence behavior of optimization algorithms.

Author: Puneet Chandna (converted from Java)
Version: 1.0.0
Since: 2025-07-22
"""

import logging
from typing import List, Dict, Any
import numpy as np

logger = logging.getLogger(__name__)


class ConvergenceReport:
    """Report containing convergence analysis results."""

    def __init__(self):
        self.convergence_iteration = 1
        self.best_fitness = 0.0
        self.convergence_ratio = 0.0
        self.average_fitness = 0.0
        self.fitness_std = 0.0
        self.improvement_rate = 0.0
        self.converged = False

    def __str__(self):
        return (f"ConvergenceReport{{iteration={self.convergence_iteration}, "
                f"best_fitness={self.best_fitness:.6f}, converged={self.converged}}}")


class ConvergenceAnalyzer:
    """
    Analyzes convergence behavior of optimization algorithms.
    Tracks fitness improvements and determines convergence status.
    """

    def __init__(self, window_size: int = 10):
        """
        Initialize the convergence analyzer.

        Args:
            window_size: Size of the convergence check window
        """
        self.window_size = window_size
        self.fitness_history: List[float] = []
        self.convergence_threshold = 1e-6  # Minimum improvement threshold
        self.max_iterations_without_improvement = 5

    def check_convergence(self, fitness_values: List[float]) -> bool:
        """
        Check if the algorithm has converged based on recent fitness values.

        Args:
            fitness_values: List of fitness values from recent iterations

        Returns:
            True if converged, False otherwise
        """
        if len(fitness_values) < self.window_size:
            return False

        # Check if fitness has stabilized (minimal improvement in recent iterations)
        recent_values = fitness_values[-self.window_size:]

        # Calculate improvement in recent window
        if len(recent_values) >= 2:
            improvements = []
            for i in range(1, len(recent_values)):
                improvement = abs(recent_values[i] - recent_values[i-1])
                improvements.append(improvement)

            avg_improvement = np.mean(improvements)
            max_improvement = max(improvements)

            # Converged if average improvement is below threshold
            converged = avg_improvement < self.convergence_threshold
            if converged:
                logger.debug(f"Convergence detected: avg_improvement={avg_improvement:.8f}, "
                           f"max_improvement={max_improvement:.8f}")
            return converged

        return False

    def analyze_convergence(self, fitness_history: List[float]) -> ConvergenceReport:
        """
        Perform comprehensive convergence analysis.

        Args:
            fitness_history: Complete fitness history

        Returns:
            ConvergenceReport with analysis results
        """
        report = ConvergenceReport()

        if not fitness_history:
            return report

        report.best_fitness = max(fitness_history) if self._is_maximization() else min(fitness_history)
        report.average_fitness = np.mean(fitness_history)
        report.fitness_std = np.std(fitness_history)

        # Find convergence iteration (first iteration where improvement becomes minimal)
        convergence_iteration = self._find_convergence_iteration(fitness_history)
        report.convergence_iteration = convergence_iteration

        # Calculate convergence ratio
        if len(fitness_history) > 1:
            total_range = abs(fitness_history[0] - fitness_history[-1])
            if total_range > 0:
                convergence_progress = abs(fitness_history[convergence_iteration - 1] - report.best_fitness)
                report.convergence_ratio = convergence_progress / total_range

        # Calculate improvement rate
        if len(fitness_history) > 1:
            total_improvement = abs(fitness_history[-1] - fitness_history[0])
            report.improvement_rate = total_improvement / len(fitness_history)

        # Check if converged
        report.converged = self.check_convergence(fitness_history)

        logger.debug(f"Convergence analysis: {report}")
        return report

    def _find_convergence_iteration(self, fitness_history: List[float]) -> int:
        """Find the iteration where convergence occurred."""
        if len(fitness_history) < self.window_size:
            return len(fitness_history)

        # Look for the first window where improvement becomes minimal
        for i in range(self.window_size, len(fitness_history)):
            window = fitness_history[i-self.window_size:i+1]
            if self._is_converged_window(window):
                return i

        return len(fitness_history)

    def _is_converged_window(self, window: List[float]) -> bool:
        """Check if a window shows convergence."""
        if len(window) < 2:
            return False

        improvements = []
        for i in range(1, len(window)):
            improvements.append(abs(window[i] - window[i-1]))

        avg_improvement = np.mean(improvements)
        return avg_improvement < self.convergence_threshold

    def _is_maximization(self) -> bool:
        """Check if this is a maximization problem (for convergence detection)."""
        # In our case, we typically minimize (lower fitness is better)
        return False

    def get_convergence_report(self) -> ConvergenceReport:
        """Get the current convergence report."""
        return self.analyze_convergence(self.fitness_history)

    def reset(self):
        """Reset the analyzer state."""
        self.fitness_history.clear()

    def add_fitness_value(self, fitness: float):
        """Add a fitness value to the history."""
        self.fitness_history.append(fitness)

        # Limit history size to prevent memory issues
        max_history_size = 1000
        if len(self.fitness_history) > max_history_size:
            self.fitness_history = self.fitness_history[-max_history_size:]