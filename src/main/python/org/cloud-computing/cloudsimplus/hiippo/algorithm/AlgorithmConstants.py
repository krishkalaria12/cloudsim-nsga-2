"""
AlgorithmConstants.java equivalent for Python
Centralized configuration for all algorithm parameters used in optimization algorithms.

Author: Puneet Chandna (converted from Java)
Version: 1.0.0
Since: 2025-07-22
"""

import logging

logger = logging.getLogger(__name__)


class AlgorithmConstants:
    """AlgorithmConstants - centralized configuration for all algorithm parameters."""

    # Hippopotamus Optimization Algorithm Parameters
    DEFAULT_POPULATION_SIZE = 30
    MIN_POPULATION_SIZE = 20
    MAX_POPULATION_SIZE = 100
    DEFAULT_MAX_ITERATIONS = 50
    MIN_ITERATIONS = 20
    MAX_ITERATIONS = 200
    DEFAULT_CONVERGENCE_THRESHOLD = 0.001
    CONVERGENCE_CHECK_WINDOW = 5

    # Algorithm Behavior Parameters
    ELITE_RATIO = 0.25
    MIN_ELITE_SIZE = 8
    INITIAL_EXPLORATION_PROB = 0.95
    FINAL_EXPLOITATION_PROB = 0.05
    EXPLORATION_DECAY_START = 0.6
    RANDOM_RESTART_PROB = 0.15

    # Position Update Parameters (for HO algorithm)
    ALPHA = 0.60  # Leader influence factor
    BETA = 0.25   # Prey influence factor
    GAMMA = 0.15  # Random walk influence factor
    LEVY_LAMBDA = 2.2

    # Fitness Function Weights
    W_UTILIZATION = 0.60  # Resource utilization weight
    W_POWER = 0.25        # Power consumption weight
    W_SLA = 0.15          # SLA violations weight

    CPU_UTILIZATION_NORM = 1.0
    RAM_UTILIZATION_NORM = 1.0
    POWER_CONSUMPTION_NORM = 2000.0
    SLA_VIOLATION_PENALTY = 0.1

    # Memory Management Parameters
    BATCH_SIZE = 15
    MEMORY_CHECK_INTERVAL = 5000
    MEMORY_WARNING_THRESHOLD = 0.85
    MAX_SOLUTION_MEMORY_BYTES = 1024 * 1024  # 1MB per solution

    # NSGA-II/GA Parameters
    GA_POPULATION_SIZE = 30
    GA_MAX_GENERATIONS = 50
    GA_CROSSOVER_RATE = 0.8
    GA_MUTATION_RATE = 0.1
    GA_TOURNAMENT_SIZE = 3

    # Validation and Precision Parameters
    EPSILON = 1e-9
    MIN_IMPROVEMENT = 1e-6
    MAX_SLA_VIOLATION_RATIO = 0.05
    MIN_RESOURCE_UTILIZATION = 0.5

    # Experiment Configuration Constants
    REPLICATION_COUNT = 5
    CONFIDENCE_LEVEL = 0.95
    SIGNIFICANCE_LEVEL = 0.05
    RANDOM_SEED = 123456

    # Scenario Scaling Constants
    VM_SCALING_FACTORS = [10, 50, 100, 200, 500]
    HOST_SCALING_FACTORS = [3, 10, 20, 40, 100]
    MAX_VMS_16GB = 500
    MAX_HOSTS_16GB = 100

    # File and Directory Constants
    RESULTS_BASE_DIR = "results"
    RAW_RESULTS_DIR = RESULTS_BASE_DIR + "/raw_results"
    STATISTICAL_RESULTS_DIR = RESULTS_BASE_DIR + "/statistical_analysis"
    PARAMETER_SENSITIVITY_DIR = RESULTS_BASE_DIR + "/parameter_sensitivity"
    SCALABILITY_DIR = RESULTS_BASE_DIR + "/scalability_analysis"
    CONVERGENCE_DIR = RESULTS_BASE_DIR + "/convergence_data"
    COMPARISON_DIR = RESULTS_BASE_DIR + "/comparison_data"

    @staticmethod
    def validate_population_size(population_size: int) -> int:
        """Validate population size parameter."""
        if population_size < AlgorithmConstants.MIN_POPULATION_SIZE or population_size > AlgorithmConstants.MAX_POPULATION_SIZE:
            message = (f"Population size must be between {AlgorithmConstants.MIN_POPULATION_SIZE} "
                      f"and {AlgorithmConstants.MAX_POPULATION_SIZE}, but was {population_size}")
            logger.error(message)
            raise ValueError(message)
        return population_size

    @staticmethod
    def validate_max_iterations(max_iterations: int) -> int:
        """Validate maximum iterations parameter."""
        if max_iterations < AlgorithmConstants.MIN_ITERATIONS or max_iterations > AlgorithmConstants.MAX_ITERATIONS:
            message = (f"Max iterations must be between {AlgorithmConstants.MIN_ITERATIONS} "
                      f"and {AlgorithmConstants.MAX_ITERATIONS}, but was {max_iterations}")
            logger.error(message)
            raise ValueError(message)
        return max_iterations

    @staticmethod
    def validate_convergence_threshold(threshold: float) -> float:
        """Validate convergence threshold parameter."""
        if threshold <= 0.0 or threshold > 0.1:
            message = f"Convergence threshold must be > 0.0 and <= 0.1, but was {threshold}"
            logger.error(message)
            raise ValueError(message)
        return threshold

    @staticmethod
    def validate_fitness_weights(w_utilization: float, w_power: float, w_sla: float):
        """Validate fitness weight parameters."""
        total = w_utilization + w_power + w_sla
        if abs(total - 1.0) > AlgorithmConstants.EPSILON:
            message = f"Fitness weights must sum to 1.0. Current sum: {total}"
            logger.error(message)
            raise ValueError(message)
        if w_utilization < 0 or w_power < 0 or w_sla < 0:
            message = "All fitness weights must be non-negative."
            logger.error(message)
            raise ValueError(message)

    @staticmethod
    def get_exploration_probability(current_iteration: int, max_iterations: int) -> float:
        """Get exploration probability based on current iteration progress."""
        if current_iteration < 0 or max_iterations <= 0 or current_iteration > max_iterations:
            return AlgorithmConstants.INITIAL_EXPLORATION_PROB

        progress = current_iteration / max_iterations
        if progress < AlgorithmConstants.EXPLORATION_DECAY_START:
            return AlgorithmConstants.INITIAL_EXPLORATION_PROB
        else:
            decay_progress = (progress - AlgorithmConstants.EXPLORATION_DECAY_START) / (1.0 - AlgorithmConstants.EXPLORATION_DECAY_START)
            return (AlgorithmConstants.INITIAL_EXPLORATION_PROB -
                   (AlgorithmConstants.INITIAL_EXPLORATION_PROB - AlgorithmConstants.FINAL_EXPLOITATION_PROB) * decay_progress)

    @staticmethod
    def estimate_memory_requirement(vm_count: int, host_count: int, population_size: int) -> int:
        """Estimate memory requirement for a scenario."""
        base_memory = 50_000_000  # 50MB base overhead
        vm_memory = vm_count * 10_000  # 10KB per VM
        host_memory = host_count * 20_000  # 20KB per host
        algorithm_memory = population_size * AlgorithmConstants.MAX_SOLUTION_MEMORY_BYTES
        return base_memory + vm_memory + host_memory + algorithm_memory

    @staticmethod
    def log_algorithm_configuration():
        """Log all key algorithm constants for debugging and reproducibility."""
        logger.info("=== Algorithm Configuration ===")
        logger.info("Population Size: {} (min: {}, max: {})".format(
            AlgorithmConstants.DEFAULT_POPULATION_SIZE,
            AlgorithmConstants.MIN_POPULATION_SIZE,
            AlgorithmConstants.MAX_POPULATION_SIZE))
        logger.info("Max Iterations: {} (min: {}, max: {})".format(
            AlgorithmConstants.DEFAULT_MAX_ITERATIONS,
            AlgorithmConstants.MIN_ITERATIONS,
            AlgorithmConstants.MAX_ITERATIONS))
        logger.info("Convergence Threshold: {}, Check Window: {}".format(
            AlgorithmConstants.DEFAULT_CONVERGENCE_THRESHOLD,
            AlgorithmConstants.CONVERGENCE_CHECK_WINDOW))
        logger.info("Position Update - Alpha: {}, Beta: {}, Gamma: {}".format(
            AlgorithmConstants.ALPHA, AlgorithmConstants.BETA, AlgorithmConstants.GAMMA))
        logger.info("Fitness Weights - Utilization: {}, Power: {}, SLA: {}".format(
            AlgorithmConstants.W_UTILIZATION, AlgorithmConstants.W_POWER, AlgorithmConstants.W_SLA))
        logger.info("Behavior - Elite Ratio: {}, Random Restart: {}".format(
            AlgorithmConstants.ELITE_RATIO, AlgorithmConstants.RANDOM_RESTART_PROB))
        logger.info("================================")