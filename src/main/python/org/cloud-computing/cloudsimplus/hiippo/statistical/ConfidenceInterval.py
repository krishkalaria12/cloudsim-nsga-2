"""
ConfidenceInterval.java equivalent for Python
Container for confidence interval calculations.

Author: Puneet Chandna (converted from Java)
Version: 1.0.0
Since: 2025-07-22
"""

import logging
import math
from typing import Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ConfidenceInterval:
    """Container for confidence interval calculations."""

    lower_bound: float
    upper_bound: float
    mean: float
    standard_error: float
    confidence_level: float
    sample_size: int
    margin_of_error: float

    # Additional statistics
    variance: Optional[float] = None
    standard_deviation: Optional[float] = None
    t_critical_value: Optional[float] = None
    z_critical_value: Optional[float] = None

    def get_width(self) -> float:
        """Get the width of the confidence interval."""
        return self.upper_bound - self.lower_bound

    def contains_value(self, value: float) -> bool:
        """Check if a value is within the confidence interval."""
        return self.lower_bound <= value <= self.upper_bound

    def get_relative_width(self) -> float:
        """Get relative width as percentage of mean."""
        if self.mean == 0:
            return float('inf')
        return (self.get_width() / abs(self.mean)) * 100.0

    def is_precise(self, threshold: float = 0.1) -> bool:
        """Check if the interval is precise (narrow relative to mean)."""
        return self.get_relative_width() < threshold * 100.0

    def __str__(self):
        return ("ConfidenceInterval[mean={:.3f}, CI=({:.3f}, {:.3f}), "
                "level={:.1f}%, width={:.3f}]".format(
                    self.mean, self.lower_bound, self.upper_bound,
                    self.confidence_level * 100, self.get_width()))