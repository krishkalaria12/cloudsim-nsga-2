"""
VM Allocation Policy implementation using NSGA-II multi-objective optimization algorithm.
This policy optimizes VM placement across hosts to minimize multiple objectives:
power consumption, resource wastage, and SLA violations.

Author: Puneet Chandna
Version: 1.0
Since: 2025-07-22
"""

import logging
import time
from typing import List, Dict, Optional, Any
from collections import deque

from ..simulation.CloudSimPlus import VmAllocationPolicy, Host, Vm, Status
from ..algorithm.NSGA2Optimization import NSGA2Optimization, VmPlacementSolution
from ..algorithm.NSGA2Parameters import NSGA2Parameters
from ..util.MemoryManager import MemoryManager

logger = logging.getLogger(__name__)


class NSGA2VmAllocationPolicy(VmAllocationPolicy):
    """
    VM Allocation Policy implementation using NSGA-II multi-objective optimization algorithm.
    """

    def __init__(self, parameters: Optional[NSGA2Parameters] = None):
        """
        Initialize the NSGA-II VM allocation policy.

        Args:
            parameters: NSGA-II algorithm parameters (default: small scale)
        """
        super().__init__([])  # Initialize with empty host list

        if parameters is None:
            parameters = NSGA2Parameters.create_small_scale()

        logger.info("Initializing NSGA2VmAllocationPolicy with parameters: %s", parameters)

        # Core components
        self.parameters = parameters
        self.nsga2_algorithm = NSGA2Optimization(parameters)

        # Tracking maps
        self.vm_host_map: Dict[Vm, Host] = {}
        self.host_vm_map: Dict[Host, List[Vm]] = {}

        # Allocation validator
        self.validator = AllocationValidator()

        # Batch optimization settings
        self.batch_optimization_enabled = True
        self.vm_allocation_queue: deque[Vm] = deque()
        self.MIN_BATCH_SIZE = 5
        self.MAX_BATCH_SIZE = 20
        self.OPTIMIZATION_TIMEOUT_MS = 60000

        # Optimization state
        self.optimization_in_progress = False
        self.convergence_iterations = 1
        self.optimization_time = 0.0
        self.best_fitness = 0.0

        logger.info("NSGA2VmAllocationPolicy initialized successfully")

    def set_host_list(self, host_list: List[Host]):
        """Set the list of hosts for this policy"""
        self.host_list = host_list
        logger.info(f"Set host list with {len(host_list)} hosts for NSGA-II policy")

    def allocate_host_for_vm(self, vm: Vm) -> bool:
        """
        Allocate a host for the specified VM using NSGA-II algorithm.
        If batch optimization is enabled, VMs are queued and processed in batches.

        Args:
            vm: The VM to allocate

        Returns:
            True if allocation was successful, False otherwise
        """
        if vm is None:
            logger.error("Cannot allocate null VM")
            return False

        logger.debug("Attempting to allocate VM {} (MIPS: {}, RAM: {}, Storage: {})".format(
            vm.id, vm.mips_demand, vm.ram_demand, vm.storage_demand))

        try:
            # Check memory before allocation
            MemoryManager.check_memory_usage("VM Allocation " + str(vm.id))

            # Check if VM is already allocated
            if vm in self.vm_host_map:
                logger.warn("VM {} is already allocated to host {}".format(
                    vm.id, self.vm_host_map[vm].id))
                return False

            # Use batch processing for optimization
            if self.batch_optimization_enabled:
                return self._handle_batch_allocation(vm)
            else:
                return self._perform_direct_allocation(vm)

        except Exception as e:
            logger.error("Error allocating VM {}: {}".format(vm.id, str(e)), exc_info=True)
            return False

    def _handle_batch_allocation(self, vm: Vm) -> bool:
        """Handle batch allocation of VMs."""
        self.vm_allocation_queue.append(vm)
        logger.debug("Added VM {} to allocation queue. Queue size: {}".format(
            vm.id, len(self.vm_allocation_queue)))

        # Check if we should trigger batch optimization
        if self._should_trigger_batch_optimization():
            success = self._perform_batch_optimization()
            # Check if the VM was actually allocated
            if success and vm in self.vm_host_map:
                return True
            else:
                # VM was not allocated, remove from queue
                try:
                    self.vm_allocation_queue.remove(vm)
                except ValueError:
                    pass
                return False

        # VM is queued for later allocation
        return True

    def _should_trigger_batch_optimization(self) -> bool:
        """Determine if batch optimization should be triggered."""
        queue_size = len(self.vm_allocation_queue)

        # Trigger if queue reaches max batch size
        if queue_size >= self.MAX_BATCH_SIZE:
            logger.info("Triggering batch optimization: queue size {} reached max batch size".format(
                queue_size))
            return True

        # Trigger if queue has minimum batch size
        if queue_size >= self.MIN_BATCH_SIZE:
            logger.info("Triggering batch optimization: queue size {} meets minimum batch size".format(
                queue_size))
            return True

        return False

    def _perform_batch_optimization(self) -> bool:
        """Perform batch optimization for queued VMs."""
        if self.optimization_in_progress:
            logger.warn("Optimization already in progress, skipping batch optimization")
            return False

        self.optimization_in_progress = True
        start_time = time.time()

        try:
            # Extract VMs from queue
            batch_size = min(len(self.vm_allocation_queue), self.MAX_BATCH_SIZE)
            vms_to_allocate = []
            for _ in range(batch_size):
                vm = self.vm_allocation_queue.popleft()
                vms_to_allocate.append(vm)

            if not vms_to_allocate:
                logger.debug("No VMs to allocate in batch")
                return True

            logger.info("Starting batch optimization for {} VMs".format(len(vms_to_allocate)))

            # Get available hosts
            available_hosts = [host for host in self.host_list
                             if hasattr(host, 'is_active') and host.is_active() or not hasattr(host, 'is_active')]

            if not available_hosts:
                logger.error("No available hosts for allocation")
                # Put VMs back in queue
                for vm in vms_to_allocate:
                    self.vm_allocation_queue.appendleft(vm)
                return False

            # Run NSGA-II optimization
            best_solution = self._run_optimization(vms_to_allocate, available_hosts)

            if best_solution is None:
                logger.error("NSGA-II algorithm failed to find a solution")
                # Put VMs back in queue
                for vm in vms_to_allocate:
                    self.vm_allocation_queue.appendleft(vm)
                return False

            # Apply the solution
            all_allocated = self._apply_solution(best_solution, vms_to_allocate)

            elapsed_time = time.time() - start_time
            logger.info("Batch optimization completed in {:.2f}s. Success rate: {}/{}".format(
                elapsed_time, best_solution.get_allocated_vm_count(), len(vms_to_allocate)))

            return all_allocated

        except Exception as e:
            logger.error("Error during batch optimization: {}".format(str(e)), exc_info=True)
            return False
        finally:
            self.optimization_in_progress = False

    def _run_optimization(self, vms: List[Vm], hosts: List[Host]) -> Optional[VmPlacementSolution]:
        """Run the NSGA-II optimization algorithm."""
        start_time = time.time()

        try:
            # Run NSGA-II algorithm
            solution = self.nsga2_algorithm.optimize(vms, hosts)

            # Update convergence tracking
            convergence_history = self.nsga2_algorithm.get_convergence_history()
            if convergence_history:
                self.convergence_iterations = len(convergence_history)
            else:
                self.convergence_iterations = 1

            self.optimization_time = time.time() - start_time

            if solution:
                self.best_fitness = solution.fitness
                logger.info("Optimization completed with best fitness: %s", self.best_fitness)

            return solution

        except Exception as e:
            logger.error("Unexpected error during optimization: {}".format(str(e)), exc_info=True)
            return None

    def _apply_solution(self, solution: VmPlacementSolution, vms: List[Vm]) -> bool:
        """Apply the optimization solution by allocating VMs to hosts."""
        success_count = 0
        failure_count = 0

        for vm in vms:
            assigned_host = solution.get_host_for_vm(vm)

            if assigned_host and self._perform_allocation(vm, assigned_host):
                success_count += 1
                logger.debug("Successfully allocated VM {} to Host {}".format(
                    vm.id, assigned_host.id))
            else:
                failure_count += 1
                logger.warn("Failed to allocate VM {} in solution".format(vm.id))

        logger.info("Solution application complete. Success: {}, Failures: {}".format(
            success_count, failure_count))

        return failure_count == 0

    def _perform_direct_allocation(self, vm: Vm) -> bool:
        """Perform direct allocation of a single VM."""
        logger.debug("Performing direct allocation for VM {} using NSGA-II algorithm".format(vm.id))

        # Get suitable hosts
        suitable_hosts = [host for host in self.host_list
                         if self._is_host_suitable_for_vm(host, vm)]

        if not suitable_hosts:
            logger.error("No suitable hosts available for VM {}".format(vm.id))
            return False

        try:
            # Try simple heuristic first
            best_host = self._find_best_host_for_vm(vm, suitable_hosts)
            if best_host and self._perform_allocation(vm, best_host):
                logger.info("Simple heuristic allocation successful: VM {} to host {}".format(
                    vm.id, best_host.id))
                return True

            # Fallback to NSGA-II for single VM
            logger.debug("Simple heuristic failed, trying NSGA-II algorithm for VM {}".format(vm.id))
            solution = self.nsga2_algorithm.optimize([vm], suitable_hosts)

            if solution and solution.get_allocated_vm_count() > 0:
                assigned_host = solution.get_host_for_vm(vm)
                if assigned_host and self._perform_allocation(vm, assigned_host):
                    logger.info("NSGA-II algorithm successfully allocated VM {} to host {}".format(
                        vm.id, assigned_host.id))
                    return True

        except Exception as e:
            logger.error("Error in NSGA-II algorithm for VM {}: {}".format(vm.id, str(e)), exc_info=True)

        logger.warn("Could not find suitable host for VM {}".format(vm.id))
        return False

    def _is_host_suitable_for_vm(self, host: Host, vm: Vm) -> bool:
        """Check if host is suitable for VM."""
        # Simple suitability check
        return (host.available_mips >= vm.mips_demand and
                host.available_ram >= vm.ram_demand and
                host.available_bw >= vm.bw_demand and
                host.available_storage >= vm.storage_demand)

    def _find_best_host_for_vm(self, vm: Vm, available_hosts: List[Host]) -> Optional[Host]:
        """Find the best host for a VM using heuristics."""
        best_host = None
        best_fitness = float('-inf')

        for host in available_hosts:
            if not self._is_host_suitable_for_vm(host, vm):
                continue

            fitness = self._calculate_host_fitness(host, vm)
            if fitness > best_fitness:
                best_fitness = fitness
                best_host = host

        return best_host

    def _calculate_host_fitness(self, host: Host, vm: Vm) -> float:
        """Calculate fitness of allocating VM to host."""
        # Simplified fitness calculation
        current_cpu_util = host.get_cpu_utilization()
        current_ram_util = host.get_ram_utilization()

        # Estimate utilization after allocation
        vm_cpu_demand = vm.mips_demand / host.mips_capacity
        vm_ram_demand = vm.ram_demand / host.ram_capacity

        new_cpu_util = current_cpu_util + vm_cpu_demand
        new_ram_util = current_ram_util + vm_ram_demand

        # Avoid overloading
        if new_cpu_util > 0.9 or new_ram_util > 0.9:
            return float('-inf')

        # Higher utilization is better, balanced usage is better
        utilization_score = (new_cpu_util + new_ram_util) / 2.0
        balance_score = 1.0 - abs(new_cpu_util - new_ram_util)

        return 0.7 * utilization_score + 0.3 * balance_score

    def _perform_allocation(self, vm: Vm, host: Host) -> bool:
        """Perform the actual VM allocation."""
        try:
            # Check suitability again
            if not self._is_host_suitable_for_vm(host, vm):
                logger.error("Host {} is not suitable for VM {} at allocation time".format(
                    host.id, vm.id))
                return False

            # Perform allocation
            if host.allocate_vm(vm):
                # Update tracking maps
                self.vm_host_map[vm] = host
                if host not in self.host_vm_map:
                    self.host_vm_map[host] = []
                self.host_vm_map[host].append(vm)

                logger.info("Successfully allocated VM {} to Host {} (CPU: {:.1f}%, RAM: {:.1f}%)".format(
                    vm.id, host.id,
                    host.get_cpu_utilization() * 100,
                    host.get_ram_utilization() * 100))

                return True
            else:
                logger.error("Host allocation failed for VM {} to Host {}".format(
                    vm.id, host.id))
                return False

        except Exception as e:
            logger.error("Error during allocation of VM {} to Host {}: {}".format(
                vm.id, host.id, str(e)), exc_info=True)
            return False

    def deallocate_host_for_vm(self, vm: Vm):
        """Deallocate VM from its host."""
        if vm is None:
            logger.error("Cannot deallocate null VM")
            return

        host = self.vm_host_map.get(vm)
        if host is None:
            logger.warn("VM {} is not allocated to any host".format(vm.id))
            return

        try:
            logger.debug("Deallocating VM {} from Host {}".format(vm.id, host.id))

            # Perform deallocation
            host.deallocate_vm(vm)

            # Update tracking maps
            del self.vm_host_map[vm]
            if host in self.host_vm_map:
                self.host_vm_map[host].remove(vm)
                if not self.host_vm_map[host]:
                    del self.host_vm_map[host]

            logger.info("Successfully deallocated VM {} from Host {}".format(
                vm.id, host.id))

        except Exception as e:
            logger.error("Error deallocating VM {} from Host {}: {}".format(
                vm.id, host.id, str(e)), exc_info=True)

    def get_host_for_vm(self, vm: Vm) -> Optional[Host]:
        """Get the host allocated to a VM."""
        return self.vm_host_map.get(vm)

    def is_vm_allocated(self, vm: Vm) -> bool:
        """Check if VM is allocated."""
        return vm in self.vm_host_map

    def get_vms_allocated_to_host(self, host: Host) -> List[Vm]:
        """Get VMs allocated to a host."""
        return self.host_vm_map.get(host, [])

    def force_optimization(self) -> bool:
        """Force immediate optimization of all allocated VMs."""
        allocated_vms = list(self.vm_host_map.keys())
        if not allocated_vms:
            logger.info("No VMs to re-optimize")
            return True

        logger.info("Forcing re-optimization of {} allocated VMs".format(len(allocated_vms)))

        try:
            # Get available hosts
            available_hosts = [host for host in self.host_list
                             if hasattr(host, 'is_active') and host.is_active()]

            if not available_hosts:
                logger.warn("No available hosts for re-optimization")
                return False

            # Run optimization
            solution = self.nsga2_algorithm.optimize(allocated_vms, available_hosts)

            if solution and solution.get_allocated_vm_count() > 0:
                # Clear current allocations
                for vm in allocated_vms:
                    self.deallocate_host_for_vm(vm)

                # Apply new solution
                result = self._apply_solution(solution, allocated_vms)

                # Update convergence tracking
                convergence_history = self.nsga2_algorithm.get_convergence_history()
                if convergence_history:
                    self.convergence_iterations = len(convergence_history)

                logger.info("Re-optimization completed with {} iterations".format(
                    self.convergence_iterations))

                return result
            else:
                logger.warn("NSGA-II algorithm failed to find solution for re-optimization")
                return False

        except Exception as e:
            logger.error("Error during re-optimization: {}".format(str(e)), exc_info=True)
            return False

    def get_queue_size(self) -> int:
        """Get current queue size."""
        return len(self.vm_allocation_queue)

    def set_batch_optimization_enabled(self, enabled: bool):
        """Enable or disable batch optimization."""
        self.batch_optimization_enabled = enabled
        logger.info("Batch optimization {}".format("enabled" if enabled else "disabled"))

    def get_parameters(self) -> NSGA2Parameters:
        """Get algorithm parameters."""
        return self.parameters

    def get_convergence_iterations(self) -> int:
        """Get convergence iterations."""
        return self.convergence_iterations

    def get_optimization_time(self) -> float:
        """Get optimization time."""
        return self.optimization_time

    def get_best_fitness(self) -> float:
        """Get best fitness."""
        return self.best_fitness

    def __str__(self):
        return "NSGA2VmAllocationPolicy[allocated={}, queued={}, hosts={}]".format(
            len(self.vm_host_map), len(self.vm_allocation_queue), len(self.host_list))


class ValidationResult:
    """Result of validation."""

    def __init__(self, is_valid: bool, violations: int = 0):
        self.is_valid = is_valid
        self.violations = violations

    def __str__(self):
        return f"ValidationResult[valid={self.is_valid}, violations={self.violations}]"


class AllocationValidator:
    """Validator for VM allocations."""

    def validate_allocation(self, hosts: List[Host]) -> ValidationResult:
        """Validate overall allocation."""
        # Basic validation - check for over-subscription
        violations = 0

        for host in hosts:
            host_vms = []
            for h, vms in self.host_vm_map.items():
                if h == host:
                    host_vms = vms
                    break

            if host_vms:
                total_mips = sum(vm.mips_demand for vm in host_vms)
                total_ram = sum(vm.ram_demand for vm in host_vms)

                if total_mips > host.mips_capacity or total_ram > host.ram_capacity:
                    violations += 1

        return ValidationResult(violations == 0, violations)

    def validate_vm_placement(self, vm: Vm, host: Host) -> ValidationResult:
        """Validate VM placement on host."""
        # Check if host can accommodate VM
        can_accommodate = (host.available_mips >= vm.mips_demand and
                          host.available_ram >= vm.ram_demand and
                          host.available_bw >= vm.bw_demand and
                          host.available_storage >= vm.storage_demand)

        return ValidationResult(can_accommodate, 0 if can_accommodate else 1)