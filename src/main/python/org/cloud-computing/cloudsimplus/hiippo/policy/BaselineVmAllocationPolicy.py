"""
BaselineVmAllocationPolicy.java equivalent for Python
Base class for baseline VM allocation policies.

Author: Puneet Chandna (converted from Java)
Version: 1.0.0
Since: 2025-07-22
"""

import logging
from typing import List, Optional, Dict, Any
from simulation.CloudSimPlus import VmAllocationPolicy, Host, Vm
from .AllocationValidator import AllocationValidator, ValidationResult

logger = logging.getLogger(__name__)


class BaselineVmAllocationPolicy(VmAllocationPolicy):
    """
    Base class for baseline VM allocation policies.
    Provides common functionality and validation for baseline allocators.
    """

    def __init__(self, host_list: Optional[List[Host]] = None):
        """
        Initialize baseline allocation policy.

        Args:
            host_list: List of available hosts
        """
        super().__init__(host_list or [])
        self.host_list = host_list or []
        self.validator = AllocationValidator()
        self.detailed_logging = False

        # Statistics
        self.allocation_attempts = 0
        self.successful_allocations = 0
        self.failed_allocations = 0

        logger.info("Initialized {} with {} hosts".format(
            self.__class__.__name__, len(self.host_list)))

    def allocate_host_for_vm(self, vm: Vm) -> bool:
        """Allocate host for VM - to be implemented by subclasses."""
        raise NotImplementedError("Subclasses must implement allocate_host_for_vm")

    def deallocate_host_for_vm(self, vm: Vm):
        """Deallocate VM from its host."""
        super().deallocate_host_for_vm(vm)

        if self.detailed_logging:
            logger.debug("Deallocated VM {} from host".format(vm.id))

    def get_host_for_vm(self, vm: Vm) -> Optional[Host]:
        """Get host allocated to VM."""
        return super().get_host_for_vm(vm)

    def is_vm_allocated(self, vm: Vm) -> bool:
        """Check if VM is allocated."""
        return super().is_vm_allocated(vm)

    def get_vms_allocated_to_host(self, host: Host) -> List[Vm]:
        """Get VMs allocated to host."""
        return super().get_vms_allocated_to_host(host)

    def set_host_list(self, host_list: List[Host]):
        """Set the list of hosts."""
        self.host_list = host_list
        logger.info("Updated {} with {} hosts".format(
            self.__class__.__name__, len(host_list)))

    def set_datacenter(self, datacenter):
        """Set the datacenter (for compatibility)."""
        # In simplified implementation, we don't need this
        pass

    def set_detailed_logging(self, enabled: bool):
        """Enable or disable detailed logging."""
        self.detailed_logging = enabled
        logger.info("Detailed logging {}".format("enabled" if enabled else "disabled"))

    def validate_allocation(self) -> ValidationResult:
        """Validate current allocation state."""
        return self.validator.validate_allocation(self.host_list)

    def get_allocation_statistics(self) -> Dict[str, Any]:
        """Get allocation statistics."""
        stats = {
            'allocation_attempts': self.allocation_attempts,
            'successful_allocations': self.successful_allocations,
            'failed_allocations': self.failed_allocations,
            'success_rate': 0.0
        }

        if self.allocation_attempts > 0:
            stats['success_rate'] = self.successful_allocations / self.allocation_attempts

        # Add host utilization stats
        stats.update(self.validator.get_allocation_summary(self.host_list))

        return stats

    def reset_statistics(self):
        """Reset allocation statistics."""
        self.allocation_attempts = 0
        self.successful_allocations = 0
        self.failed_allocations = 0
        logger.debug("Reset allocation statistics")

    def find_suitable_hosts(self, vm: Vm) -> List[Host]:
        """Find hosts suitable for the given VM."""
        suitable = []
        for host in self.host_list:
            if self._is_host_suitable_for_vm(host, vm):
                suitable.append(host)

        if self.detailed_logging:
            logger.debug("Found {} suitable hosts for VM {}".format(len(suitable), vm.id))

        return suitable

    def _is_host_suitable_for_vm(self, host: Host, vm: Vm) -> bool:
        """Check if host is suitable for VM."""
        # Basic suitability check
        return (vm.mips_demand <= host.available_mips and
                vm.ram_demand <= host.available_ram and
                vm.bw_demand <= host.available_bw and
                vm.storage_demand <= host.available_storage and
                vm.pe_count <= host.pe_count)

    def record_allocation_attempt(self, success: bool):
        """Record an allocation attempt."""
        self.allocation_attempts += 1
        if success:
            self.successful_allocations += 1
        else:
            self.failed_allocations += 1

    def get_name(self) -> str:
        """Get policy name."""
        return self.__class__.__name__

    def __str__(self):
        return "{}[hosts={}, attempts={}, success_rate={:.1f}%]".format(
            self.__class__.__name__, len(self.host_list), self.allocation_attempts,
            self.get_allocation_statistics().get('success_rate', 0) * 100)