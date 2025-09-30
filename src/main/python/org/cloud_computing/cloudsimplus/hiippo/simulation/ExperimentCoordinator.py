"""
Coordinates the entire experimental workflow for the NSGA-II research.
Manages memory constraints, runs experiments in batches, performs statistical analysis,
and generates comparison reports.

Author: Puneet Chandna
Version: 1.0.0
Since: 2025-07-22
"""

import logging
import time
from typing import List, Dict, Any, Optional
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

from ..util.RunManager import RunManager
from ..util.CSVResultsWriter import CSVResultsWriter
from ..util.MemoryManager import MemoryManager
from ..statistical.ComparisonAnalyzer import ComparisonAnalyzer
from ..statistical.StatisticalValidator import StatisticalValidator
from .ExperimentRunner import ExperimentRunner

logger = logging.getLogger(__name__)


class ExperimentCoordinator:
    """
    Coordinates the entire experimental workflow for the NSGA-II research.
    """

    def __init__(self, batch_size: int = 5, parallel_execution: bool = False):
        """
        Create a new ExperimentCoordinator.

        Args:
            batch_size: Size of replication batches for memory management
            parallel_execution: Enable parallel experiment execution
        """
        if batch_size <= 0:
            raise ValueError("Batch size must be positive")

        self.batch_size = batch_size
        self.parallel_execution = parallel_execution
        self.experiment_status: Dict[str, ExperimentStatus] = {}
        self.all_results: Dict[str, List[Any]] = {}
        self.experiment_id = self._generate_experiment_id()

        # Initialize components
        self.executor = ThreadPoolExecutor(max_workers=4) if parallel_execution else None
        self.progress_tracker = ProgressTracker()
        self.statistical_validator = StatisticalValidator()
        self.comparison_analyzer = ComparisonAnalyzer()

        # Algorithms to test
        self.algorithms = ["NSGA-II", "FirstFit"]

        # Scenarios (will be loaded from config)
        self.scenarios = ["Micro", "Small", "Medium"]
        self.scenario_specs = self._create_default_scenario_specs()

        CSVResultsWriter.initialize_with_run_manager()

        logger.info("ExperimentCoordinator initialized - ID: {}, Batch Size: {}, Parallel: {}".format(
            self.experiment_id, batch_size, parallel_execution))

    def configure_experiments(self):
        """Configure the experimental setup and validate system requirements."""
        logger.info("Configuring experimental setup...")

        # Check system requirements
        self._check_system_requirements()

        # Initialize experiment status tracking
        for algorithm in self.algorithms:
            for scenario in self.scenarios:
                key = "{}_{}".format(algorithm, scenario)
                self.experiment_status[key] = ExperimentStatus(algorithm, scenario)

        # Log experimental configuration
        self._log_experimental_configuration()

        logger.info("Experimental configuration completed successfully")

    def run_complete_experiment(self):
        """Run the complete experimental suite with all algorithms and scenarios."""
        logger.info("Starting complete experimental suite - Experiment ID: {}".format(self.experiment_id))
        start_time = time.time()

        try:
            # Calculate total experiments
            total_experiments = len(self.algorithms) * len(self.scenarios) * 5  # 5 replications
            self.progress_tracker.initialize_task("Complete Experiment", total_experiments)
            completed = 0

            # Process scenarios
            for scenario in self.scenarios:
                spec = self.scenario_specs.get(scenario)
                if not self._check_memory_for_scenario(spec):
                    logger.warn("Skipping scenario {} due to memory constraints".format(scenario))
                    completed += len(self.algorithms) * 5
                    continue

                # Run all algorithms for this scenario
                try:
                    completed += self._run_scenario_batch(scenario, completed, total_experiments)
                except Exception as e:
                    logger.error("Error in scenario {}: {}".format(scenario, str(e)), exc_info=True)
                    self._handle_scenario_error(scenario, e)

                # Cleanup between scenarios
                self._cleanup_between_scenarios()

            # Perform statistical analysis
            self._perform_statistical_analysis()

            # Generate comparison reports
            self._generate_comparison_reports()

            # Log completion summary
            duration = time.time() - start_time
            self._log_completion_summary(duration)

        except Exception as e:
            logger.error("Critical error in experiment execution", exc_info=True)
            raise RuntimeError("Experiment execution failed") from e
        finally:
            self._cleanup()

    def _run_scenario_batch(self, scenario: str, start_count: int, total_count: int) -> int:
        """Run experiments for a specific scenario across all algorithms."""
        self.progress_tracker.set_current_scenario(scenario)
        spec = self.scenario_specs[scenario]
        self.progress_tracker.print_info("Starting scenario batch: {} (VMs: {}, Hosts: {})".format(
            scenario, spec.vm_count, spec.host_count))

        # Check memory
        MemoryManager.check_memory_usage("Scenario Start: {}".format(scenario))

        completed = 0
        for algorithm in self.algorithms:
            self.progress_tracker.set_current_algorithm(algorithm)
            experiment_key = "{}_{}".format(algorithm, scenario)
            status = self.experiment_status[experiment_key]
            status.start_time = time.time()

            try:
                # Run replications in batches
                for replication in range(5):  # 5 replications
                    try:
                        self.progress_tracker.set_current_replication(replication)
                        result = self._run_single_experiment(algorithm, scenario, replication)
                        if result:
                            self._save_result(result)
                            self.progress_tracker.increment_completed()
                        completed += 1
                    except Exception as e:
                        logger.error("Failed experiment: {} {} rep {}: {}".format(
                            algorithm, scenario, replication, str(e)), exc_info=True)

                status.status = ExperimentStatus.Status.COMPLETED
                status.end_time = time.time()

            except Exception as e:
                self.progress_tracker.print_error("Failed to complete {} on scenario {}: {}".format(
                    algorithm, scenario, str(e)))
                status.status = ExperimentStatus.Status.FAILED
                status.error_message = str(e)

        self.progress_tracker.print_info("Completed scenario batch: {}".format(scenario))
        return completed

    def _run_single_experiment(self, algorithm: str, scenario: str, replication: int):
        """Run a single experiment."""
        logger.debug("Running experiment: {} {} replication {}".format(algorithm, scenario, replication))

        try:
            runner = ExperimentRunner()
            result = runner.run_experiment(algorithm, scenario, replication)

            if result:
                result.set_experiment_id(self.experiment_id)
                result.set_timestamp(datetime.now())

            return result

        except Exception as e:
            logger.error("Failed single experiment: {} {} rep {}: {}".format(
                algorithm, scenario, replication, str(e)), exc_info=True)
            # Return failed result
            return self._create_failed_result(algorithm, scenario, replication, str(e))

    def _save_result(self, result):
        """Save experiment result."""
        if result is None:
            logger.warn("Attempted to save null result")
            return

        try:
            # Save to memory for analysis
            key = "{}_{}".format(result.get_algorithm(), result.get_scenario())
            if key not in self.all_results:
                self.all_results[key] = []
            self.all_results[key].append(result)

            # Save to CSV
            CSVResultsWriter.write_result(result)

            # Update experiment status
            status = self.experiment_status.get(key)
            if status:
                if result.is_failed():
                    status.failed += 1
                else:
                    status.completed += 1

        except Exception as e:
            logger.error("Failed to save result for {} {} rep {}: {}".format(
                result.get_algorithm(), result.get_scenario(),
                result.get_replication(), str(e)), exc_info=True)

    def _create_failed_result(self, algorithm: str, scenario: str, replication: int, error: str):
        """Create a failed experiment result."""
        # This would need to match the Java ExperimentResult structure
        # For now, return a simple dict
        return {
            'algorithm': algorithm,
            'scenario': scenario,
            'replication': replication,
            'failed': True,
            'error': error,
            'resource_utilization_cpu': 0.0,
            'resource_utilization_ram': 0.0,
            'power_consumption': 0.0,
            'sla_violations': 0,
            'execution_time': 0.0,
            'vm_allocated': 0,
            'vm_total': 0,
            'timestamp': datetime.now(),
            'experiment_id': self.experiment_id
        }

    def _perform_statistical_analysis(self):
        """Perform statistical analysis on all collected results."""
        logger.info("Starting statistical analysis...")

        try:
            # Validate minimum sample size
            for key, results in self.all_results.items():
                if len(results) < 30:
                    logger.warn("Insufficient samples for {}: {} (minimum 30 required)".format(
                        key, len(results)))

            # Perform statistical tests for each scenario
            for scenario in self.scenarios:
                self._perform_scenario_analysis(scenario)

            # Perform overall comparison analysis
            self.comparison_analyzer.analyze_all_results(self.all_results)

            logger.info("Statistical analysis completed successfully")

        except Exception as e:
            logger.error("Statistical analysis failed", exc_info=True)

    def _perform_scenario_analysis(self, scenario: str):
        """Perform statistical analysis for a specific scenario."""
        logger.info("Analyzing scenario: {}".format(scenario))

        try:
            # Collect results for this scenario
            scenario_results = {}
            for algorithm in self.algorithms:
                key = "{}_{}".format(algorithm, scenario)
                if key in self.all_results:
                    scenario_results[algorithm] = self.all_results[key]

            if len(scenario_results) < 2:
                logger.warn("Insufficient algorithms for comparison in scenario: {}".format(scenario))
                return

            # Perform statistical validation
            self.statistical_validator.validate_scenario_results(scenario, scenario_results)

        except Exception as e:
            logger.error("Failed to analyze scenario: {}".format(scenario), exc_info=True)

    def _generate_comparison_reports(self):
        """Generate comparison reports from the experimental results."""
        logger.info("Generating comparison reports...")

        try:
            # Generate summary statistics
            if ExperimentConfig.ENABLE_REPORT_GENERATION:
                CSVResultsWriter.write_summary_statistics(self.all_results)

            # Generate comparison charts data
            if ExperimentConfig.ENABLE_REPORT_GENERATION:
                self.comparison_analyzer.generate_comparison_data(self.all_results)

            logger.info("Comparison reports generated successfully")

        except Exception as e:
            logger.error("Failed to generate comparison reports", exc_info=True)

    def _check_system_requirements(self):
        """Check system requirements before starting experiments."""
        logger.info("Checking system requirements...")

        # Memory check
        try:
            import psutil
            memory = psutil.virtual_memory()
            if memory.available < 2 * 1024 * 1024 * 1024:  # 2GB
                logger.warn("Low available memory: {:.1f} MB".format(memory.available / 1024 / 1024))
        except ImportError:
            logger.warn("psutil not available for memory checking")

        logger.info("System requirements check passed")

    def _check_memory_for_scenario(self, spec) -> bool:
        """Check if sufficient memory is available for a scenario."""
        if spec is None:
            return False

        has_memory = MemoryManager.has_enough_memory_for_scenario(spec.vm_count, spec.host_count)

        if not has_memory:
            logger.warn("Insufficient memory for scenario {} (VMs: {}, Hosts: {})".format(
                spec.name, spec.vm_count, spec.host_count))

        return has_memory

    def _cleanup_between_scenarios(self):
        """Perform cleanup between scenarios."""
        logger.info("Cleaning up between scenarios...")

        import gc
        gc.collect()

        try:
            time.sleep(1.0)  # Give system time to clean up
        except KeyboardInterrupt:
            pass

        MemoryManager.check_memory_usage("Post-scenario cleanup")

    def _handle_scenario_error(self, scenario: str, error: Exception):
        """Handle errors that occur during scenario execution."""
        logger.error("Scenario {} failed: {}".format(scenario, str(error)))

        # Update status for all algorithms in this scenario
        for algorithm in self.algorithms:
            key = "{}_{}".format(algorithm, scenario)
            status = self.experiment_status.get(key)
            if status and status.status != ExperimentStatus.Status.COMPLETED:
                status.status = ExperimentStatus.Status.FAILED
                status.error_message = str(error)

    def _log_experimental_configuration(self):
        """Log the experimental configuration."""
        logger.info("=== Experimental Configuration ===")
        logger.info("Experiment ID: {}".format(self.experiment_id))
        logger.info("Algorithms: {}".format(self.algorithms))
        logger.info("Scenarios: {}".format(self.scenarios))
        logger.info("Replications per experiment: 5")
        logger.info("Total experiments: {}".format(
            len(self.algorithms) * len(self.scenarios) * 5))
        logger.info("Batch size: {}".format(self.batch_size))
        logger.info("Parallel execution: {}".format(self.parallel_execution))
        logger.info("============================")

    def _log_completion_summary(self, duration: float):
        """Log the completion summary."""
        logger.info("=== Experiment Completion Summary ===")
        logger.info("Experiment ID: {}".format(self.experiment_id))
        logger.info("Total duration: {:.1f} minutes".format(duration / 60))

        # Count successful experiments
        successful = sum(1 for status in self.experiment_status.values()
                        if status.status == ExperimentStatus.Status.COMPLETED)
        failed = sum(1 for status in self.experiment_status.values()
                    if status.status == ExperimentStatus.Status.FAILED)
        skipped = sum(1 for status in self.experiment_status.values()
                     if status.status == ExperimentStatus.Status.SKIPPED)

        logger.info("Successful experiments: {}".format(successful))
        logger.info("Failed experiments: {}".format(failed))
        logger.info("Skipped experiments: {}".format(skipped))
        logger.info("=================================")

    def _generate_experiment_id(self) -> str:
        """Generate a unique experiment ID."""
        return "EXP_PYTHON_" + datetime.now().strftime("%Y%m%d_%H%M%S")

    def _create_default_scenario_specs(self):
        """Create default scenario specifications."""
        return {
            "Micro": ScenarioSpec("Micro", 5, 2),
            "Small": ScenarioSpec("Small", 20, 5),
            "Medium": ScenarioSpec("Medium", 50, 10)
        }

    def _cleanup(self):
        """Clean up resources after experiment completion."""
        logger.info("Cleaning up resources...")

        if self.executor:
            self.executor.shutdown(wait=True)

        # Clear large data structures
        self.all_results.clear()
        self.experiment_status.clear()

        import gc
        gc.collect()

        logger.info("Cleanup completed")

    def get_experiment_status(self):
        """Get the current experiment status."""
        return self.experiment_status.copy()

    def get_experiment_id(self) -> str:
        """Get the experiment ID."""
        return self.experiment_id


class ExperimentStatus:
    """Represents the status of an experiment."""

    class Status:
        PENDING = "pending"
        RUNNING = "running"
        COMPLETED = "completed"
        FAILED = "failed"
        SKIPPED = "skipped"

    def __init__(self, algorithm: str, scenario: str):
        self.algorithm = algorithm
        self.scenario = scenario
        self.status = self.Status.PENDING
        self.start_time = 0.0
        self.end_time = 0.0
        self.completed = 0
        self.failed = 0
        self.error_message = ""

    def get_duration(self) -> float:
        """Get experiment duration."""
        if self.end_time > 0 and self.start_time > 0:
            return self.end_time - self.start_time
        return 0.0


class ScenarioSpec:
    """Represents a test scenario specification."""

    def __init__(self, name: str, vm_count: int, host_count: int):
        self.name = name
        self.vm_count = vm_count
        self.host_count = host_count


class ProgressTracker:
    """Tracks experiment progress."""

    def __init__(self):
        self.current_task = ""
        self.total_tasks = 0
        self.completed_tasks = 0
        self.current_scenario = ""
        self.current_algorithm = ""
        self.current_replication = 0

    def initialize_task(self, task: str, total: int):
        """Initialize a new task."""
        self.current_task = task
        self.total_tasks = total
        self.completed_tasks = 0
        logger.info("Initialized task: {} (total: {})".format(task, total))

    def increment_completed(self):
        """Increment completed tasks counter."""
        self.completed_tasks += 1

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
        logger.info(message)

    def print_error(self, message: str):
        """Print error message."""
        logger.error(message)


# Import here to avoid circular imports
from util import ExperimentConfig