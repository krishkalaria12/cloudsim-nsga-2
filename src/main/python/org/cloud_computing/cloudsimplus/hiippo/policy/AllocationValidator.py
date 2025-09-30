"""
AllocationValidator.java equivalent for Python
Validates VM allocation constraints and feasibility.

Author: Puneet Chandna (converted from Java)
Version: 1.0.0
Since: 2025-07-22
"""

import logging
from typing import List, Dict, Any, Optional
from ..simulation.CloudSimPlus import Host, Vm

logger = logging.getLogger(__name__)


class ValidationResult:
    """Result of validation operation."""

    def __init__(self, is_valid: bool, violations: int = 0, messages: List[str] = None):
        self.is_valid = is_valid
        self.violations = violations
        self.messages = messages or []

    def add_message(self, message: str):
        """Add a validation message."""
        self.messages.append(message)

    def __str__(self):
        return "ValidationResult[valid={}, violations={}, messages={}]".format(
            self.is_valid, self.violations, len(self.messages))


class AllocationValidator:
    """Validates VM allocation constraints and feasibility."""

    def __init__(self):
        pass

    def validate_allocation(self, hosts: List[Host]) -> ValidationResult:
        """
        Validate overall allocation across all hosts.

        Args:
            hosts: List of hosts to validate

        Returns:
            Validation result
        """
        result = ValidationResult(True, 0)
        total_violations = 0

        for host in hosts:
            host_result = self.validate_host_allocation(host)
            if not host_result.is_valid:
                result.is_valid = False
                total_violations += host_result.violations
                result.messages.extend(["Host {}: {}".format(host.id, msg)
                                      for msg in host_result.messages])

        result.violations = total_violations

        if not result.is_valid:
            logger.warn("Allocation validation failed with {} violations".format(total_violations))
        else:
            logger.debug("Allocation validation passed")

        return result

    def validate_host_allocation(self, host: Host) -> ValidationResult:
        """
        Validate allocation for a single host.

        Args:
            host: Host to validate

        Returns:
            Validation result for this host
        """
        result = ValidationResult(True, 0)

        # Get VMs allocated to this host (simplified - would need host.vm_list in real impl)
        allocated_vms = getattr(host, 'vm_list', [])

        if not allocated_vms:
            return result  # Empty host is always valid

        # Check resource constraints
        total_mips = sum(vm.mips_demand for vm in allocated_vms)
        total_ram = sum(vm.ram_demand for vm in allocated_vms)
        total_bw = sum(vm.bw_demand for vm in allocated_vms)
        total_storage = sum(vm.storage_demand for vm in allocated_vms)

        violations = 0

        if total_mips > host.mips_capacity:
            violations += 1
            result.add_message("CPU over-subscription: {} > {}".format(total_mips, host.mips_capacity))
            result.is_valid = False

        if total_ram > host.ram_capacity:
            violations += 1
            result.add_message("RAM over-subscription: {} > {}".format(total_ram, host.ram_capacity))
            result.is_valid = False

        if total_bw > host.bw_capacity:
            violations += 1
            result.add_message("Bandwidth over-subscription: {} > {}".format(total_bw, host.bw_capacity))
            result.is_valid = False

        if total_storage > host.storage_capacity:
            violations += 1
            result.add_message("Storage over-subscription: {} > {}".format(total_storage, host.storage_capacity))
            result.is_valid = False

        # Check for conflicting PE requirements
        pe_usage = sum(vm.pe_count for vm in allocated_vms)
        if pe_usage > host.pe_count:
            violations += 1
            result.add_message("PE over-subscription: {} > {}".format(pe_usage, host.pe_count))
            result.is_valid = False

        result.violations = violations

        return result

    def validate_vm_placement(self, vm: Vm, host: Host) -> ValidationResult:
        """
        Validate placement of a specific VM on a specific host.

        Args:
            vm: VM to place
            host: Target host

        Returns:
            Validation result
        """
        result = ValidationResult(True, 0)

        # Check individual resource requirements
        if vm.mips_demand > host.available_mips:
            result.is_valid = False
            result.violations += 1
            result.add_message("Insufficient CPU: {} required, {} available".format(
                vm.mips_demand, host.available_mips))

        if vm.ram_demand > host.available_ram:
            result.is_valid = False
            result.violations += 1
            result.add_message("Insufficient RAM: {} required, {} available".format(
                vm.ram_demand, host.available_ram))

        if vm.bw_demand > host.available_bw:
            result.is_valid = False
            result.violations += 1
            result.add_message("Insufficient bandwidth: {} required, {} available".format(
                vm.bw_demand, host.available_bw))

        if vm.storage_demand > host.available_storage:
            result.is_valid = False
            result.violations += 1
            result.add_message("Insufficient storage: {} required, {} available".format(
                vm.storage_demand, host.available_storage))

        if vm.pe_count > host.pe_count:
            result.is_valid = False
            result.violations += 1
            result.add_message("Insufficient PEs: {} required, {} available".format(
                vm.pe_count, host.pe_count))

        return result

    def validate_solution_feasibility(self, solution: Dict[Vm, Host],
                                    hosts: List[Host]) -> ValidationResult:
        """
        Validate overall feasibility of a VM placement solution.

        Args:
            solution: VM to host mapping
            hosts: Available hosts

        Returns:
            Validation result
        """
        result = ValidationResult(True, 0)

        # Check that all VMs are placed
        placed_vms = set(solution.keys())
        all_vms = set()  # Would need to be passed in

        # For now, just validate the given solution
        host_usage = {host: [] for host in hosts}

        for vm, host in solution.items():
            if host not in host_usage:
                result.is_valid = False
                result.violations += 1
                result.add_message("VM {} assigned to unknown host {}".format(vm.id, host.id))
                continue

            host_usage[host].append(vm)

        # Validate each host's allocation
        for host, vms in host_usage.items():
            if vms:
                host_result = self.validate_host_allocation_for_vms(host, vms)
                if not host_result.is_valid:
                    result.is_valid = False
                    result.violations += host_result.violations
                    result.messages.extend(host_result.messages)

        return result

    def validate_host_allocation_for_vms(self, host: Host, vms: List[Vm]) -> ValidationResult:
        """Validate host allocation for a list of VMs."""
        result = ValidationResult(True, 0)

        # Calculate total requirements
        total_mips = sum(vm.mips_demand for vm in vms)
        total_ram = sum(vm.ram_demand for vm in vms)
        total_bw = sum(vm.bw_demand for vm in vms)
        total_storage = sum(vm.storage_demand for vm in vms)
        total_pe = sum(vm.pe_count for vm in vms)

        # Check constraints
        if total_mips > host.mips_capacity:
            result.is_valid = False
            result.violations += 1
            result.add_message("Host {} CPU over-subscription".format(host.id))

        if total_ram > host.ram_capacity:
            result.is_valid = False
            result.violations += 1
            result.add_message("Host {} RAM over-subscription".format(host.id))

        if total_bw > host.bw_capacity:
            result.is_valid = False
            result.violations += 1
            result.add_message("Host {} bandwidth over-subscription".format(host.id))

        if total_storage > host.storage_capacity:
            result.is_valid = False
            result.violations += 1
            result.add_message("Host {} storage over-subscription".format(host.id))

        if total_pe > host.pe_count:
            result.is_valid = False
            result.violations += 1
            result.add_message("Host {} PE over-subscription".format(host.id))

        return result

    def get_allocation_summary(self, hosts: List[Host]) -> Dict[str, Any]:
        """Get summary of current allocation state."""
        summary = {
            'total_hosts': len(hosts),
            'active_hosts': 0,
            'total_vms': 0,
            'total_cpu_utilization': 0.0,
            'total_ram_utilization': 0.0,
            'total_power_consumption': 0.0
        }

        for host in hosts:
            if hasattr(host, 'get_cpu_utilization') and host.get_cpu_utilization() > 0:
                summary['active_hosts'] += 1

            summary['total_cpu_utilization'] += host.get_cpu_utilization()
            summary['total_ram_utilization'] += host.get_ram_utilization()
            summary['total_power_consumption'] += host.get_power_consumption()

            # Count VMs (simplified)
            vms_on_host = getattr(host, 'vm_list', [])
            summary['total_vms'] += len(vms_on_host)

        # Calculate averages
        if summary['active_hosts'] > 0:
            summary['avg_cpu_utilization'] = summary['total_cpu_utilization'] / summary['active_hosts']
            summary['avg_ram_utilization'] = summary['total_ram_utilization'] / summary['active_hosts']
        else:
            summary['avg_cpu_utilization'] = 0.0
            summary['avg_ram_utilization'] = 0.0

        return summary