"""
GeneticAlgorithmAllocation.java equivalent for Python
Simple genetic algorithm for VM placement.

Author: Puneet Chandna (converted from Java)
Version: 1.0.0
Since: 2025-07-22
"""

import logging
import random
from typing import List, Optional, Dict, Any
from ..simulation.CloudSimPlus import VmAllocationPolicy, Host, Vm, HostSuitability
from ..algorithm.ConvergenceAnalyzer import ConvergenceAnalyzer

logger = logging.getLogger(__name__)


class GeneticAlgorithmAllocation(VmAllocationPolicy):
    """
    Simple Genetic Algorithm for VM placement optimization.
    Uses basic GA operations: selection, crossover, mutation.
    """

    def __init__(self, host_list: Optional[List[Host]] = None):
        """
        Initialize GA allocation policy.

        Args:
            host_list: List of available hosts
        """
        super().__init__(host_list or [])
        self.host_list = host_list or []

        # GA parameters
        self.population_size = 20
        self.max_generations = 30
        self.crossover_rate = 0.8
        self.mutation_rate = 0.1
        self.tournament_size = 3

        # Tracking
        self.convergence_iterations = 1
        self.optimization_time = 0.0
        self.best_fitness = 0.0

        self.convergence_analyzer = ConvergenceAnalyzer()
        logger.info("Initialized GeneticAlgorithmAllocation with {} hosts".format(len(self.host_list)))

    def allocate_host_for_vm(self, vm: Vm) -> bool:
        """Allocate single VM using GA approach."""
        if vm is None:
            logger.error("Cannot allocate null VM")
            return False

        logger.debug("GA allocation for VM {} (MIPS: {}, RAM: {}, BW: {})".format(
            vm.id, vm.mips_demand, vm.ram_demand, vm.bw_demand))

        # For single VM, just find best fit
        suitable_hosts = [host for host in self.host_list if host.is_suitable_for_vm(vm)]

        if not suitable_hosts:
            logger.warn("GA found no suitable host for VM {}".format(vm.id))
            return False

        # Simple fitness-based selection
        best_host = max(suitable_hosts, key=lambda h: self._calculate_host_fitness(h, vm))

        success = best_host.allocate_vm(vm)
        if success:
            logger.debug("GA allocated VM {} to Host {}".format(vm.id, best_host.id))
            return True
        else:
            logger.warn("GA failed to allocate VM {} to Host {} despite validation".format(
                vm.id, best_host.id))
            return False

    def force_optimization(self) -> bool:
        """Force optimization of all allocated VMs."""
        allocated_vms = [vm for vm in self._get_all_vms() if vm.host is not None]

        if not allocated_vms:
            logger.info("No VMs to optimize")
            return True

        logger.info("GA optimizing {} allocated VMs".format(len(allocated_vms)))

        try:
            # Simple GA optimization
            solution = self._run_ga_optimization(allocated_vms, self.host_list)

            if solution:
                # Clear current allocations
                for vm in allocated_vms:
                    if vm.host:
                        vm.host.deallocate_vm(vm)

                # Apply new solution
                return self._apply_solution(solution, allocated_vms)
            else:
                logger.warn("GA optimization failed")
                return False

        except Exception as e:
            logger.error("GA optimization error: {}".format(str(e)), exc_info=True)
            return False

    def _run_ga_optimization(self, vms: List[Vm], hosts: List[Host]) -> Optional[Dict[Vm, Host]]:
        """Run simple GA optimization."""
        # Initialize population
        population = self._initialize_population(vms, hosts)

        best_solution = None
        best_fitness = float('-inf')

        # Evolution loop
        for generation in range(self.max_generations):
            # Evaluate fitness
            fitness_scores = [self._evaluate_solution(sol, vms) for sol in population]

            # Track best solution
            max_fitness_idx = fitness_scores.index(max(fitness_scores))
            if fitness_scores[max_fitness_idx] > best_fitness:
                best_fitness = fitness_scores[max_fitness_idx]
                best_solution = population[max_fitness_idx].copy()

            # Create new population
            new_population = []

            # Elitism - keep best solution
            new_population.append(best_solution.copy())

            # Generate offspring
            while len(new_population) < self.population_size:
                # Selection
                parent1 = self._tournament_selection(population, fitness_scores)
                parent2 = self._tournament_selection(population, fitness_scores)

                # Crossover
                offspring1, offspring2 = self._crossover(parent1, parent2)

                # Mutation
                offspring1 = self._mutate(offspring1, vms, hosts)
                offspring2 = self._mutate(offspring2, vms, hosts)

                new_population.extend([offspring1, offspring2])

            population = new_population[:self.population_size]

        self.best_fitness = best_fitness
        self.convergence_iterations = self.max_generations

        return best_solution

    def _initialize_population(self, vms: List[Vm], hosts: List[Host]) -> List[Dict[Vm, Host]]:
        """Initialize random population."""
        population = []

        for _ in range(self.population_size):
            solution = {}
            for vm in vms:
                # Random host assignment (ensure suitability)
                suitable_hosts = [h for h in hosts if h.is_suitable_for_vm(vm)]
                if suitable_hosts:
                    solution[vm] = random.choice(suitable_hosts)
                else:
                    solution[vm] = hosts[0]  # Fallback
            population.append(solution)

        return population

    def _evaluate_solution(self, solution: Dict[Vm, Host], vms: List[Vm]) -> float:
        """Evaluate solution fitness."""
        # Simple fitness: minimize resource wastage
        total_utilization = 0.0
        active_hosts = set()

        for vm, host in solution.items():
            active_hosts.add(host)
            # Simplified utilization calculation
            cpu_util = vm.mips_demand / host.mips_capacity
            ram_util = vm.ram_demand / host.ram_capacity
            total_utilization += (cpu_util + ram_util) / 2.0

        # Penalize inactive hosts and low utilization
        fitness = total_utilization / len(active_hosts) if active_hosts else 0.0
        return fitness

    def _tournament_selection(self, population: List[Dict[Vm, Host]],
                            fitness_scores: List[float]) -> Dict[Vm, Host]:
        """Tournament selection."""
        tournament = random.sample(list(zip(population, fitness_scores)), self.tournament_size)
        return max(tournament, key=lambda x: x[1])[0]

    def _crossover(self, parent1: Dict[Vm, Host], parent2: Dict[Vm, Host]) -> tuple:
        """Single-point crossover."""
        if random.random() > self.crossover_rate:
            return parent1.copy(), parent2.copy()

        vms = list(parent1.keys())
        crossover_point = random.randint(1, len(vms) - 1)

        offspring1 = {}
        offspring2 = {}

        for i, vm in enumerate(vms):
            if i < crossover_point:
                offspring1[vm] = parent1[vm]
                offspring2[vm] = parent2[vm]
            else:
                offspring1[vm] = parent2[vm]
                offspring2[vm] = parent1[vm]

        return offspring1, offspring2

    def _mutate(self, solution: Dict[Vm, Host], vms: List[Vm], hosts: List[Host]) -> Dict[Vm, Host]:
        """Mutation operator."""
        mutated = solution.copy()

        for vm in vms:
            if random.random() < self.mutation_rate:
                # Change host assignment
                suitable_hosts = [h for h in hosts if h.is_suitable_for_vm(vm)]
                if suitable_hosts:
                    mutated[vm] = random.choice(suitable_hosts)

        return mutated

    def _apply_solution(self, solution: Dict[Vm, Host], vms: List[Vm]) -> bool:
        """Apply solution to VMs."""
        success_count = 0

        for vm in vms:
            host = solution.get(vm)
            if host and host.allocate_vm(vm):
                success_count += 1
                logger.debug("GA applied VM {} to Host {}".format(vm.id, host.id))
            else:
                logger.warn("GA failed to apply VM {} to solution host".format(vm.id))

        return success_count == len(vms)

    def _calculate_host_fitness(self, host: Host, vm: Vm) -> float:
        """Calculate fitness for host-VM pair."""
        # Simple fitness: prefer higher utilization
        cpu_util_after = (host.mips_capacity - host.available_mips + vm.mips_demand) / host.mips_capacity
        ram_util_after = (host.ram_capacity - host.available_ram + vm.ram_demand) / host.ram_capacity

        # Balanced utilization
        balance = 1.0 - abs(cpu_util_after - ram_util_after)
        utilization = (cpu_util_after + ram_util_after) / 2.0

        return 0.7 * utilization + 0.3 * balance

    def _get_all_vms(self) -> List[Vm]:
        """Get all VMs from all hosts."""
        all_vms = []
        for host in self.host_list:
            # This is a simplified approach - in real implementation,
            # we'd need to track VMs separately
            all_vms.extend(getattr(host, 'vm_list', []))
        return all_vms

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
        logger.info("Updated GeneticAlgorithmAllocation with {} hosts".format(len(host_list)))

    def get_convergence_iterations(self) -> int:
        """Get convergence iterations."""
        return self.convergence_iterations

    def get_optimization_time(self) -> float:
        """Get optimization time."""
        return self.optimization_time

    def get_name(self) -> str:
        """Get policy name."""
        return "GeneticAlgorithmAllocation"

    def __str__(self):
        return "GeneticAlgorithmAllocation[hosts={}, pop_size={}, max_gen={}]".format(
            len(self.host_list), self.population_size, self.max_generations)