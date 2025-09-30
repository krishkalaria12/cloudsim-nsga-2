"""
ANOVAResult.java equivalent for Python
Container for ANOVA statistical test results.

Author: Puneet Chandna (converted from Java)
Version: 1.0.0
Since: 2025-07-22
"""

import logging
from typing import Dict, List, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ANOVAResult:
    """Container for ANOVA statistical test results."""

    f_statistic: float
    p_value: float
    degrees_of_freedom_between: int
    degrees_of_freedom_within: int
    sum_of_squares_between: float
    sum_of_squares_within: float
    mean_square_between: float
    mean_square_within: float

    # Group means and counts
    group_means: Dict[str, float]
    group_counts: Dict[str, int]

    # Effect size measures
    eta_squared: float = 0.0
    omega_squared: float = 0.0

    # Post-hoc test results (optional)
    post_hoc_results: Dict[str, Any] = None

    def is_significant(self, alpha: float = 0.05) -> bool:
        """Check if the result is statistically significant."""
        return self.p_value < alpha

    def get_effect_size_interpretation(self) -> str:
        """Get interpretation of effect size."""
        if self.eta_squared < 0.01:
            return "Negligible effect"
        elif self.eta_squared < 0.06:
            return "Small effect"
        elif self.eta_squared < 0.14:
            return "Medium effect"
        else:
            return "Large effect"

    def __str__(self):
        return ("ANOVAResult[F={:.3f}, p={:.4f}, significant={}, effect={}]".format(
            self.f_statistic, self.p_value, self.is_significant(),
            self.get_effect_size_interpretation()))