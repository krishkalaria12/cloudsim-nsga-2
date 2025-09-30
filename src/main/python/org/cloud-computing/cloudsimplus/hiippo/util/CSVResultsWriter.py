"""
CSV results writer for experiment data persistence and analysis.

Author: Puneet Chandna
Version: 1.0.0
Since: 2025-07-22
"""

import csv
import os
import logging
from datetime import datetime
from typing import Dict, List, Any

logger = logging.getLogger(__name__)


class ExperimentResult:
    """Represents an experiment result for CSV writing."""

    def __init__(self):
        self.algorithm = ""
        self.scenario = ""
        self.replication = 0
        self.resource_utilization_cpu = 0.0
        self.resource_utilization_ram = 0.0
        self.power_consumption = 0.0
        self.sla_violations = 0
        self.execution_time = 0.0
        self.vm_allocated = 0
        self.vm_total = 0
        self.convergence_iterations = 1
        self.final_fitness = 0.0
        self.timestamp = datetime.now()
        self.experiment_id = ""
        self.failed = False

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for CSV writing."""
        return {
            'experiment_id': self.experiment_id,
            'algorithm': self.algorithm,
            'scenario': self.scenario,
            'replication': self.replication,
            'timestamp': self.timestamp.isoformat(),
            'resource_utilization_cpu': self.resource_utilization_cpu,
            'resource_utilization_ram': self.resource_utilization_ram,
            'power_consumption': self.power_consumption,
            'sla_violations': self.sla_violations,
            'execution_time': self.execution_time,
            'vm_allocated': self.vm_allocated,
            'vm_total': self.vm_total,
            'convergence_iterations': self.convergence_iterations,
            'final_fitness': self.final_fitness,
            'failed': self.failed
        }


class CSVResultsWriter:
    """CSV results writer for experiment data."""

    _instance = None
    _results_dir = "results"
    _raw_results_file = None

    def __init__(self):
        self._ensure_directories()

    @classmethod
    def get_instance(cls):
        """Get singleton instance."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def initialize_with_run_manager(cls):
        """Initialize with RunManager paths."""
        # Simplified initialization
        cls._results_dir = "results"
        cls._raw_results_file = os.path.join(cls._results_dir, "experiment_results.csv")
        cls.get_instance()._ensure_directories()

    def _ensure_directories(self):
        """Ensure results directories exist."""
        os.makedirs(self._results_dir, exist_ok=True)

    @classmethod
    def write_result(cls, result):
        """Write experiment result to CSV."""
        writer = cls.get_instance()

        # Convert result to dict if needed
        if hasattr(result, 'to_dict'):
            data = result.to_dict()
        elif isinstance(result, dict):
            data = result
        else:
            # Try to extract attributes
            data = {}
            for attr in ['experiment_id', 'algorithm', 'scenario', 'replication',
                        'resource_utilization_cpu', 'resource_utilization_ram',
                        'power_consumption', 'sla_violations', 'execution_time',
                        'vm_allocated', 'vm_total', 'convergence_iterations',
                        'final_fitness', 'timestamp']:
                if hasattr(result, attr):
                    value = getattr(result, attr)
                    if hasattr(value, 'isoformat'):  # datetime
                        value = value.isoformat()
                    data[attr] = value
                elif hasattr(result, f'get_{attr}'):
                    value = getattr(result, f'get_{attr}')()
                    if hasattr(value, 'isoformat'):  # datetime
                        value = value.isoformat()
                    data[attr] = value

            # Mark as failed if no algorithm
            data['failed'] = 'algorithm' not in data

        # Write to CSV
        writer._write_to_csv(data)

    def _write_to_csv(self, data: Dict[str, Any]):
        """Write data to CSV file."""
        file_exists = os.path.exists(self._raw_results_file)

        try:
            with open(self._raw_results_file, 'a', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['experiment_id', 'algorithm', 'scenario', 'replication',
                            'timestamp', 'resource_utilization_cpu', 'resource_utilization_ram',
                            'power_consumption', 'sla_violations', 'execution_time',
                            'vm_allocated', 'vm_total', 'convergence_iterations',
                            'final_fitness', 'failed']

                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                # Write header if file doesn't exist
                if not file_exists:
                    writer.writeheader()

                # Write data
                writer.writerow(data)

            logger.debug("Wrote result to CSV: {}".format(data.get('algorithm', 'unknown')))

        except Exception as e:
            logger.error("Failed to write to CSV: {}".format(str(e)), exc_info=True)

    @classmethod
    def write_summary_statistics(cls, all_results: Dict[str, List]):
        """Write summary statistics to CSV."""
        logger.info("Writing summary statistics...")

        try:
            summary_file = os.path.join(cls._results_dir, "summary_statistics.csv")

            with open(summary_file, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['algorithm_scenario', 'count', 'avg_cpu_util', 'avg_ram_util',
                            'avg_power', 'avg_exec_time', 'total_sla_violations']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                for key, results in all_results.items():
                    if not results:
                        continue

                    # Calculate statistics
                    valid_results = [r for r in results if not getattr(r, 'failed', False)]

                    if valid_results:
                        avg_cpu = sum(getattr(r, 'resource_utilization_cpu', 0) for r in valid_results) / len(valid_results)
                        avg_ram = sum(getattr(r, 'resource_utilization_ram', 0) for r in valid_results) / len(valid_results)
                        avg_power = sum(getattr(r, 'power_consumption', 0) for r in valid_results) / len(valid_results)
                        avg_exec = sum(getattr(r, 'execution_time', 0) for r in valid_results) / len(valid_results)
                        total_sla = sum(getattr(r, 'sla_violations', 0) for r in valid_results)

                        writer.writerow({
                            'algorithm_scenario': key,
                            'count': len(valid_results),
                            'avg_cpu_util': avg_cpu,
                            'avg_ram_util': avg_ram,
                            'avg_power': avg_power,
                            'avg_exec_time': avg_exec,
                            'total_sla_violations': total_sla
                        })

            logger.info("Summary statistics written to: {}".format(summary_file))

        except Exception as e:
            logger.error("Failed to write summary statistics: {}".format(str(e)), exc_info=True)