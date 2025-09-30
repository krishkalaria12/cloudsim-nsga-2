"""
Configuration parameters for the NSGA-II algorithm.
This class encapsulates all tunable parameters used by the NSGA-II algorithm,
providing both default values and validation for research-grade experiments.

Author: Puneet Chandna
Version: 1.0.0
Since: 2025-07-22
"""

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class NSGA2Parameters:
    """
    Configuration parameters for the NSGA-II algorithm.
    """

    # Default constants (matching Java version)
    DEFAULT_POPULATION_SIZE = 30
    DEFAULT_MAX_ITERATIONS = 50
    DEFAULT_CONVERGENCE_THRESHOLD = 0.001
    DEFAULT_CROSSOVER_PROBABILITY = 0.8
    DEFAULT_MUTATION_PROBABILITY = 0.1
    DEFAULT_CROSSOVER_DISTRIBUTION_INDEX = 20.0
    DEFAULT_MUTATION_DISTRIBUTION_INDEX = 20.0
    DEFAULT_TOURNAMENT_SIZE = 3

    # Fitness weights
    W_UTILIZATION = 0.60
    W_POWER = 0.25
    W_SLA = 0.15

    def __init__(self):
        """Initialize with default parameters optimized for 16GB memory systems."""
        self.population_size = self.DEFAULT_POPULATION_SIZE
        self.max_iterations = self.DEFAULT_MAX_ITERATIONS
        self.convergence_threshold = self.DEFAULT_CONVERGENCE_THRESHOLD

        # Genetic operator parameters
        self.crossover_probability = self.DEFAULT_CROSSOVER_PROBABILITY
        self.mutation_probability = self.DEFAULT_MUTATION_PROBABILITY
        self.crossover_distribution_index = self.DEFAULT_CROSSOVER_DISTRIBUTION_INDEX
        self.mutation_distribution_index = self.DEFAULT_MUTATION_DISTRIBUTION_INDEX

        # Selection parameters
        self.tournament_size = self.DEFAULT_TOURNAMENT_SIZE

        # Fitness function weights (normalized to sum to 1.0)
        self.weight_utilization = self.W_UTILIZATION
        self.weight_power = self.W_POWER
        self.weight_sla = self.W_SLA

        # Memory management parameters
        self.batch_size = 15
        self.memory_check_interval = 5000

        # Convergence tracking
        self.enable_convergence_tracking = True
        self.convergence_window_size = 10

        self.validate_parameters()
        logger.info("Initialized NSGA2Parameters with defaults: %s", self)

    def __str__(self):
        return (f"NSGA2Parameters{{population_size={self.population_size}, "
                f"max_iterations={self.max_iterations}, "
                f"crossover_prob={self.crossover_probability:.2f}, "
                f"mutation_prob={self.mutation_probability:.2f}, "
                f"weights=[{self.weight_utilization:.2f},{self.weight_power:.2f},{self.weight_sla:.2f}]}}")

    def validate_parameters(self):
        """Validate all parameters."""
        if self.population_size <= 0:
            raise ValueError(f"Population size must be positive, got: {self.population_size}")

        if self.max_iterations <= 0:
            raise ValueError(f"Max iterations must be positive, got: {self.max_iterations}")

        if not (0.0 <= self.convergence_threshold <= 1.0):
            raise ValueError(f"Convergence threshold must be between 0.0 and 1.0, got: {self.convergence_threshold}")

        if not (0.0 <= self.crossover_probability <= 1.0):
            raise ValueError(f"Crossover probability must be between 0.0 and 1.0, got: {self.crossover_probability}")

        if not (0.0 <= self.mutation_probability <= 1.0):
            raise ValueError(f"Mutation probability must be between 0.0 and 1.0, got: {self.mutation_probability}")

        if self.crossover_distribution_index <= 0.0:
            raise ValueError(f"Crossover distribution index must be positive, got: {self.crossover_distribution_index}")

        if self.mutation_distribution_index <= 0.0:
            raise ValueError(f"Mutation distribution index must be positive, got: {self.mutation_distribution_index}")

        if self.tournament_size <= 1:
            raise ValueError(f"Tournament size must be > 1, got: {self.tournament_size}")

        weight_sum = self.weight_utilization + self.weight_power + self.weight_sla
        if abs(weight_sum - 1.0) > 0.001:
            raise ValueError(f"Fitness weights must sum to 1.0, current sum: {weight_sum}")

        if self.batch_size <= 0:
            raise ValueError(f"Batch size must be positive, got: {self.batch_size}")

    def copy(self):
        """Create a deep copy of this parameters instance."""
        copy = NSGA2Parameters()
        copy.population_size = self.population_size
        copy.max_iterations = self.max_iterations
        copy.convergence_threshold = self.convergence_threshold
        copy.crossover_probability = self.crossover_probability
        copy.mutation_probability = self.mutation_probability
        copy.crossover_distribution_index = self.crossover_distribution_index
        copy.mutation_distribution_index = self.mutation_distribution_index
        copy.tournament_size = self.tournament_size
        copy.weight_utilization = self.weight_utilization
        copy.weight_power = self.weight_power
        copy.weight_sla = self.weight_sla
        copy.batch_size = self.batch_size
        copy.memory_check_interval = self.memory_check_interval
        copy.enable_convergence_tracking = self.enable_convergence_tracking
        copy.convergence_window_size = self.convergence_window_size
        return copy

    @classmethod
    def create_small_scale(cls):
        """Create parameters optimized for small-scale experiments."""
        params = cls()
        params.population_size = 10
        params.max_iterations = 25
        params.batch_size = 5
        logger.info("Created small-scale NSGA-II parameters: %s", params)
        return params

    @classmethod
    def create_large_scale(cls):
        """Create parameters optimized for large-scale experiments."""
        params = cls()
        params.population_size = 50
        params.max_iterations = 100
        params.batch_size = 20
        logger.info("Created large-scale NSGA-II parameters: %s", params)
        return params

    @classmethod
    def create_for_sensitivity(cls, parameter_name: str, value: float):
        """Create parameters for parameter sensitivity analysis."""
        params = cls()

        param_map = {
            "population": "population_size",
            "populationsize": "population_size",
            "iterations": "max_iterations",
            "maxiterations": "max_iterations",
            "crossover": "crossover_probability",
            "crossoverprobability": "crossover_probability",
            "mutation": "mutation_probability",
            "mutationprobability": "mutation_probability",
            "utilization": "weight_utilization",
            "weightutilization": "weight_utilization"
        }

        if parameter_name.lower() in param_map:
            attr_name = param_map[parameter_name.lower()]
            setattr(params, attr_name, value)

            # Adjust related weights if needed
            if parameter_name.lower() in ["utilization", "weightutilization"]:
                # Redistribute remaining weight
                remaining = 1.0 - value
                params.weight_power = remaining * 0.5
                params.weight_sla = remaining * 0.5

            params.validate_parameters()
            logger.info("Created sensitivity parameters for %s=%s: %s", parameter_name, value, params)
        else:
            raise ValueError(f"Unknown parameter: {parameter_name}")

        return params

    # Getters and setters with validation
    @property
    def population_size(self):
        return self._population_size

    @population_size.setter
    def population_size(self, value):
        if value <= 0:
            raise ValueError(f"Population size must be positive, got: {value}")
        self._population_size = value

    @property
    def max_iterations(self):
        return self._max_iterations

    @max_iterations.setter
    def max_iterations(self, value):
        if value <= 0:
            raise ValueError(f"Max iterations must be positive, got: {value}")
        self._max_iterations = value

    @property
    def crossover_probability(self):
        return self._crossover_probability

    @crossover_probability.setter
    def crossover_probability(self, value):
        if not (0.0 <= value <= 1.0):
            raise ValueError(f"Crossover probability must be between 0.0 and 1.0, got: {value}")
        self._crossover_probability = value

    @property
    def mutation_probability(self):
        return self._mutation_probability

    @mutation_probability.setter
    def mutation_probability(self, value):
        if not (0.0 <= value <= 1.0):
            raise ValueError(f"Mutation probability must be between 0.0 and 1.0, got: {value}")
        self._mutation_probability = value

    @property
    def weight_utilization(self):
        return self._weight_utilization

    @weight_utilization.setter
    def weight_utilization(self, value):
        if not (0.0 <= value <= 1.0):
            raise ValueError(f"Weight utilization must be between 0.0 and 1.0, got: {value}")
        self._weight_utilization = value

    @property
    def weight_power(self):
        return self._weight_power

    @weight_power.setter
    def weight_power(self, value):
        if not (0.0 <= value <= 1.0):
            raise ValueError(f"Weight power must be between 0.0 and 1.0, got: {value}")
        self._weight_power = value

    @property
    def weight_sla(self):
        return self._weight_sla

    @weight_sla.setter
    def weight_sla(self, value):
        if not (0.0 <= value <= 1.0):
            raise ValueError(f"Weight SLA must be between 0.0 and 1.0, got: {value}")
        self._weight_sla = value