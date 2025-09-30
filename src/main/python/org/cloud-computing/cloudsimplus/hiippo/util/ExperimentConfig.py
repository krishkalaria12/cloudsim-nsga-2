"""
Configuration constants and utilities for experiments.

Author: Puneet Chandna
Version: 1.0.0
Since: 2025-07-22
"""

import random
import logging
from typing import Dict

logger = logging.getLogger(__name__)


class ExperimentConfig:
    """Configuration constants and utilities for experiments."""

    # Experiment parameters
    REPLICATION_COUNT = 5
    CONFIDENCE_LEVEL = 0.95
    SIGNIFICANCE_LEVEL = 0.05
    RANDOM_SEED = 123456

    # Report generation flags
    ENABLE_REPORT_GENERATION = True

    # Memory management
    MAX_MEMORY_MB = 4096  # 4GB limit for safety

    # Algorithm parameters
    DEFAULT_POPULATION_SIZE = 30
    DEFAULT_MAX_ITERATIONS = 50

    @staticmethod
    def initialize_random_seed(replication: int):
        """Initialize random seed for reproducibility."""
        seed = ExperimentConfig.RANDOM_SEED + replication
        random.seed(seed)
        logger.debug("Initialized random seed: {}".format(seed))

    @staticmethod
    def get_scenario_specifications() -> Dict[str, list]:
        """Get scenario specifications mapping."""
        return {
            "Micro": [5, 2],      # [vm_count, host_count]
            "Small": [20, 5],
            "Medium": [50, 10],
            "Large": [100, 20],
            "XLarge": [200, 40],
            "Enterprise": [500, 100]
        }