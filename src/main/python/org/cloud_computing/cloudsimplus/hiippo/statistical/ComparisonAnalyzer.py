"""
Statistical comparison analyzer for experiment results.

Author: Puneet Chandna
Version: 1.0.0
Since: 2025-07-22
"""

import logging
from typing import Dict, List, Any

logger = logging.getLogger(__name__)


class ComparisonAnalyzer:
    """Analyzes and compares results from different algorithms."""

    def analyze_all_results(self, all_results: Dict[str, List[Any]]):
        """Analyze all experimental results."""
        logger.info("Starting comparison analysis of {} result sets".format(len(all_results)))

        try:
            # Simple analysis - just log summary statistics
            for key, results in all_results.items():
                if results:
                    valid_results = [r for r in results if not getattr(r, 'failed', False)]
                    logger.info("Analysis for {}: {} total results, {} valid".format(
                        key, len(results), len(valid_results)))

                    if valid_results:
                        # Calculate basic statistics
                        avg_cpu = sum(getattr(r, 'resource_utilization_cpu', 0) for r in valid_results) / len(valid_results)
                        avg_power = sum(getattr(r, 'power_consumption', 0) for r in valid_results) / len(valid_results)
                        logger.info("  Average CPU utilization: {:.3f}".format(avg_cpu))
                        logger.info("  Average power consumption: {:.2f}".format(avg_power))

        except Exception as e:
            logger.error("Error in comparison analysis: {}".format(str(e)), exc_info=True)

    def generate_comparison_data(self, all_results: Dict[str, List[Any]]):
        """Generate comparison data for reporting."""
        logger.info("Generating comparison data...")

        try:
            # Simple data generation - could be extended for charts
            comparison_data = {}

            for key, results in all_results.items():
                if results:
                    valid_results = [r for r in results if not getattr(r, 'failed', False)]
                    if valid_results:
                        comparison_data[key] = {
                            'count': len(valid_results),
                            'avg_cpu': sum(getattr(r, 'resource_utilization_cpu', 0) for r in valid_results) / len(valid_results),
                            'avg_ram': sum(getattr(r, 'resource_utilization_ram', 0) for r in valid_results) / len(valid_results),
                            'avg_power': sum(getattr(r, 'power_consumption', 0) for r in valid_results) / len(valid_results)
                        }

            logger.info("Generated comparison data for {} algorithms".format(len(comparison_data)))

        except Exception as e:
            logger.error("Error generating comparison data: {}".format(str(e)), exc_info=True)