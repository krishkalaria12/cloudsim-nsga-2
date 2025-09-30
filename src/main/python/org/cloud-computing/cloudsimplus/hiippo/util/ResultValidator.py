"""
Result validation utilities for experiment results.

Author: Puneet Chandna
Version: 1.0.0
Since: 2025-07-22
"""

import logging

logger = logging.getLogger(__name__)


class ResultValidator:
    """Validates experiment results."""

    @staticmethod
    def validate_results(result):
        """Validate experiment results."""
        errors = []

        # Check required fields
        if not hasattr(result, 'get_algorithm') or not result.get_algorithm():
            errors.append("Algorithm name is missing")

        if not hasattr(result, 'get_scenario') or not result.get_scenario():
            errors.append("Scenario name is missing")

        if not hasattr(result, 'get_replication') or result.get_replication() < 0:
            errors.append("Invalid replication number")

        # Check metric ranges
        if hasattr(result, 'resource_utilization_cpu'):
            cpu_util = result.resource_utilization_cpu
            if cpu_util < 0 or cpu_util > 1:
                errors.append("CPU utilization out of range [0,1]: {}".format(cpu_util))

        if hasattr(result, 'resource_utilization_ram'):
            ram_util = result.resource_utilization_ram
            if ram_util < 0 or ram_util > 1:
                errors.append("RAM utilization out of range [0,1]: {}".format(ram_util))

        if hasattr(result, 'power_consumption') and result.power_consumption < 0:
            errors.append("Power consumption cannot be negative")

        if hasattr(result, 'sla_violations') and result.sla_violations < 0:
            errors.append("SLA violations cannot be negative")

        if hasattr(result, 'execution_time') and result.execution_time <= 0:
            errors.append("Execution time must be positive")

        # Check VM allocation consistency
        if hasattr(result, 'vm_allocated') and hasattr(result, 'vm_total'):
            if result.vm_allocated > result.vm_total:
                errors.append("Allocated VMs cannot exceed total VMs")

        if errors:
            error_msg = "Result validation failed: " + "; ".join(errors)
            logger.error(error_msg)
            if hasattr(result, 'set_valid'):
                result.set_valid(False)
                result.set_validation_message(error_msg)
            raise ValidationException(error_msg)
        else:
            logger.debug("Result validation passed")


class ValidationException(Exception):
    """Exception raised for validation errors."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message