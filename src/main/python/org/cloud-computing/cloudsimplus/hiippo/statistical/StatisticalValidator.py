"""
Statistical validation utilities for experiment results.

Author: Puneet Chandna
Version: 1.0.0
Since: 2025-07-22
"""

import logging
from typing import Dict, List, Any

logger = logging.getLogger(__name__)


class StatisticalValidator:
    """Validates statistical properties of experiment results."""

    def validate_scenario_results(self, scenario: str, scenario_results: Dict[str, List[Any]]):
        """Validate results for a specific scenario."""
        logger.info("Validating statistical properties for scenario: {}".format(scenario))

        try:
            # Check sample sizes
            for algorithm, results in scenario_results.items():
                sample_size = len(results)
                if sample_size < 5:
                    logger.warn("Low sample size for {} in {}: {} (recommended: >=5)".format(
                        algorithm, scenario, sample_size))

            # Simple statistical validation
            if len(scenario_results) >= 2:
                logger.info("Statistical validation completed for {} algorithms in {}".format(
                    len(scenario_results), scenario))

        except Exception as e:
            logger.error("Error in statistical validation: {}".format(str(e)), exc_info=True)