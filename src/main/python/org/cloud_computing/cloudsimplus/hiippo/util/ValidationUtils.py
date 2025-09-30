"""
ValidationUtils.java equivalent for Python
Utility functions for validation operations.

Author: Puneet Chandna (converted from Java)
Version: 1.0.0
Since: 2025-07-22
"""

import logging
from typing import List, Any, Optional

logger = logging.getLogger(__name__)


class ValidationUtils:
    """Utility functions for validation operations."""

    @staticmethod
    def validate_not_null(obj: Any, name: str):
        """Validate that object is not null."""
        if obj is None:
            raise ValueError("{} cannot be null".format(name))

    @staticmethod
    def validate_not_empty(collection: List[Any], name: str):
        """Validate that collection is not empty."""
        if not collection:
            raise ValueError("{} cannot be empty".format(name))

    @staticmethod
    def validate_positive(value: float, name: str):
        """Validate that value is positive."""
        if value <= 0:
            raise ValueError("{} must be positive, got: {}".format(name, value))

    @staticmethod
    def validate_range(value: float, min_val: float, max_val: float, name: str):
        """Validate that value is within range."""
        if value < min_val or value > max_val:
            raise ValueError("{} must be between {} and {}, got: {}".format(
                name, min_val, max_val, value))

    @staticmethod
    def validate_list_elements_not_null(lst: List[Any], name: str):
        """Validate that all elements in list are not null."""
        for i, item in enumerate(lst):
            if item is None:
                raise ValueError("{}[{}] cannot be null".format(name, i))

    @staticmethod
    def validate_vm_host_assignment(vm, host) -> bool:
        """Validate VM-host assignment compatibility."""
        if vm is None or host is None:
            return False

        # Check resource requirements
        if hasattr(vm, 'mips_demand') and hasattr(host, 'available_mips'):
            if vm.mips_demand > host.available_mips:
                return False

        if hasattr(vm, 'ram_demand') and hasattr(host, 'available_ram'):
            if vm.ram_demand > host.available_ram:
                return False

        if hasattr(vm, 'bw_demand') and hasattr(host, 'available_bw'):
            if vm.bw_demand > host.available_bw:
                return False

        if hasattr(vm, 'storage_demand') and hasattr(host, 'available_storage'):
            if vm.storage_demand > host.available_storage:
                return False

        return True

    @staticmethod
    def validate_scenario_configuration(scenario_name: str, vm_count: int, host_count: int):
        """Validate scenario configuration parameters."""
        ValidationUtils.validate_not_null(scenario_name, "scenario_name")
        ValidationUtils.validate_positive(vm_count, "vm_count")
        ValidationUtils.validate_positive(host_count, "host_count")

        if vm_count > 1000:
            logger.warn("Large VM count in scenario {}: {}".format(scenario_name, vm_count))

        if host_count > 200:
            logger.warn("Large host count in scenario {}: {}".format(scenario_name, host_count))

    @staticmethod
    def validate_algorithm_parameters(algorithm_name: str, **params):
        """Validate algorithm-specific parameters."""
        ValidationUtils.validate_not_null(algorithm_name, "algorithm_name")

        if algorithm_name.upper() == "NSGA-II":
            # Validate NSGA-II parameters
            if 'population_size' in params:
                ValidationUtils.validate_positive(params['population_size'], "population_size")

            if 'max_iterations' in params:
                ValidationUtils.validate_positive(params['max_iterations'], "max_iterations")

            if 'crossover_probability' in params:
                ValidationUtils.validate_range(params['crossover_probability'], 0.0, 1.0,
                                             "crossover_probability")

            if 'mutation_probability' in params:
                ValidationUtils.validate_range(params['mutation_probability'], 0.0, 1.0,
                                             "mutation_probability")

        elif algorithm_name.upper() == "HO":
            # Validate HO parameters
            if 'population_size' in params:
                ValidationUtils.validate_positive(params['population_size'], "population_size")

            if 'max_iterations' in params:
                ValidationUtils.validate_positive(params['max_iterations'], "max_iterations")

            if 'alpha' in params:
                ValidationUtils.validate_range(params['alpha'], 0.0, 1.0, "alpha")

    @staticmethod
    def validate_experiment_results(results: List[Any]):
        """Validate experiment results consistency."""
        if not results:
            logger.warn("Empty results list")
            return

        for i, result in enumerate(results):
            if result is None:
                logger.error("Null result at index {}".format(i))
                continue

            # Check required attributes
            required_attrs = ['algorithm', 'scenario', 'replication']
            for attr in required_attrs:
                if not hasattr(result, attr) or getattr(result, attr) is None:
                    logger.error("Missing required attribute '{}' in result {}".format(attr, i))

    @staticmethod
    def sanitize_string(s: str, max_length: int = 100) -> str:
        """Sanitize string input."""
        if s is None:
            return ""

        # Remove potentially problematic characters
        sanitized = str(s).strip()
        if len(sanitized) > max_length:
            sanitized = sanitized[:max_length] + "..."

        return sanitized

    @staticmethod
    def validate_file_path(file_path: str, must_exist: bool = False) -> bool:
        """Validate file path."""
        if not file_path:
            return False

        if must_exist and not os.path.exists(file_path):
            logger.error("File does not exist: {}".format(file_path))
            return False

        # Check for directory traversal attempts
        if ".." in file_path or file_path.startswith("/"):
            logger.warn("Potentially unsafe file path: {}".format(file_path))
            return False

        return True