"""
BestFitAllocation.java equivalent for Python
Best Fit VM allocation policy implementation.

Author: Puneet Chandna (converted from Java)
Version: 1.0.0
Since: 2025-07-22
"""

import logging
from typing import List, Optional
from ..simulation.CloudSimPlus import VmAllocationPolicy, Host, Vm, HostSuitability

logger = logging.getLogger(__name__)


class BestFitAllocation(VmAllocationPolicy):
    """
    Best Fit VM allocation policy.
    Allocates VMs to hosts with the smallest remaining capacity that can fit the VM.
    """

    def __init__(self, host_list: Optional[List[Host]] = None):
        """
        Initialize Best Fit allocation policy.

        Args:
            host_list: List of available hosts
        """
        super().__init__(host_list or [])
        self.host_list = host_list or []
        logger.info("Initialized BestFitAllocation with {} hosts".format(len(self.host_list)))

    def allocate_host_for_vm(self, vm: Vm) -> bool:
        """
        Allocate a host for the VM using Best Fit strategy.

        Args:
            vm: VM to allocate

        Returns:
            True if allocation successful, False otherwise
        """
        if vm is None:
            logger.error("Cannot allocate null VM")
            return False

        logger.debug("BestFit allocation for VM {} (MIPS: {}, RAM: {}, BW: {})".format(
            vm.id, vm.mips_demand, vm.ram_demand, vm.bw_demand))

        # Find the host with smallest remaining capacity that can fit the VM
        best_host = None
        min_remaining_capacity = float('inf')

        for host in self.host_list:
            if not host.is_suitable_for_vm(vm):
                continue

            # Calculate remaining capacity (CPU-focused for simplicity)
            remaining_capacity = host.mips_capacity - host.available_mips

            if remaining_capacity < min_remaining_capacity:
                min_remaining_capacity = remaining_capacity
                best_host = host

        if best_host:
            success = best_host.allocate_vm(vm)
            if success:
                logger.debug("BestFit allocated VM {} to Host {} (remaining capacity: {:.0f})".format(
                    vm.id, best_host.id, min_remaining_capacity))
                return True
            else:
                logger.warn("BestFit failed to allocate VM {} to Host {} despite validation".format(
                    vm.id, best_host.id))
                return False
        else:
            logger.warn("BestFit found no suitable host for VM {}".format(vm.id))
            return False

    def deallocate_host_for_vm(self, vm: Vm):
        """Deallocate VM from its host."""
        super().deallocate_host_for_vm(vm)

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
        logger.info("Updated BestFitAllocation with {} hosts".format(len(host_list)))

    def get_name(self) -> str:
        """Get policy name."""
        return "BestFitAllocation"

    def __str__(self):
        return "BestFitAllocation[hosts={}]".format(len(self.host_list))