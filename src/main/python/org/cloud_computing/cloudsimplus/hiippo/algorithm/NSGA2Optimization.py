"""
Implementation of NSGA-II algorithm for multi-objective VM placement optimization.
This algorithm optimizes VM placement across hosts to minimize multiple objectives:
power consumption, resource wastage, and SLA violations.

Uses pymoo framework for NSGA-II implementation with integer encoding for VM-to-Host mappings.

Author: Puneet Chandna
Version: 1.0.0
Since: 2025-07-22
"""

import logging
import numpy as np
from typing import List, Dict, Any, Optional, Tuple

from ..simulation.CloudSimPlus import Host, Vm, CloudSimPlus
from .NSGA2Parameters import NSGA2Parameters

# Import pymoo modules only when needed (lazy import)
def _import_pymoo():
    """Lazy import of pymoo modules to avoid import errors if not installed."""
    try:
        from pymoo.algorithms.moo.nsga2 import NSGA2
        from pymoo.core.problem import Problem
        from pymoo.core.variable import Integer
        from pymoo.optimize import minimize
        from pymoo.operators.crossover.sbx import SBX
        from pymoo.operators.mutation.pm import PM
        from pymoo.operators.sampling.rnd import IntegerRandomSampling
        from pymoo.operators.selection.tournament import TournamentSelection
        from pymoo.termination import get_termination
        return NSGA2, Problem, Integer, minimize, SBX, PM, IntegerRandomSampling, TournamentSelection, get_termination
    except ImportError as e:
        raise ImportError(f"pymoo is required for NSGA-II optimization but is not installed. Please install it with: pip install pymoo") from e

logger = logging.getLogger(__name__)


class VmPlacementSolution:
    """Represents a VM placement solution"""

    def __init__(self):
        self.allocations: Dict[Vm, Host] = {}
        self.fitness = 0.0

    def add_mapping(self, vm: Vm, host: Host):
        """Add VM to host mapping"""
        self.allocations[vm] = host

    def get_host_for_vm(self, vm: Vm) -> Optional[Host]:
        """Get host for a specific VM"""
        return self.allocations.get(vm)

    def get_allocations(self) -> Dict[Vm, Host]:
        """Get all allocations"""
        return self.allocations.copy()

    def get_host_vms_map(self) -> Dict[Host, List[Vm]]:
        """Get mapping of hosts to their VMs"""
        host_vms = {}
        for vm, host in self.allocations.items():
            if host not in host_vms:
                host_vms[host] = []
            host_vms[host].append(vm)
        return host_vms

    def get_allocated_vm_count(self) -> int:
        """Get number of allocated VMs"""
        return len(self.allocations)

    def copy(self):
        """Create a copy of this solution"""
        copy = VmPlacementSolution()
        copy.allocations = self.allocations.copy()
        copy.fitness = self.fitness
        return copy


class NSGA2Optimization:
    """
    Implementation of NSGA-II algorithm for multi-objective VM placement optimization.
    """

    def __init__(self, parameters: NSGA2Parameters):
        """
        Initialize NSGA-II optimizer.

        Args:
            parameters: NSGA-II algorithm parameters
        """
        self.parameters = parameters
        self.convergence_history: List[np.ndarray] = []
        self.best_fitness_history: List[float] = []

        logger.info("Initialized NSGA2Optimization with parameters: %s", parameters)

    def optimize(self, vms: List[Vm], hosts: List[Host]) -> VmPlacementSolution:
        """
        Main optimization method that finds the optimal VM placement solution using NSGA-II.

        Args:
            vms: List of VMs to place
            hosts: List of available hosts

        Returns:
            Best solution found by NSGA-II
        """
        if not vms:
            raise ValueError("VM list cannot be empty")
        if not hosts:
            raise ValueError("Host list cannot be empty")

        logger.info(f"Starting NSGA-II optimization for {len(vms)} VMs and {len(hosts)} hosts")

        try:
            # Lazy import pymoo modules
            NSGA2, Problem, Integer, minimize, SBX, PM, IntegerRandomSampling, TournamentSelection, get_termination = _import_pymoo()

            # Create the multi-objective problem
            problem = VmPlacementProblem(Problem, Integer, vms, hosts, self.parameters)

            # Configure NSGA-II algorithm
            algorithm = NSGA2(
                pop_size=self.parameters.population_size,
                sampling=IntegerRandomSampling(),
                crossover=SBX(
                    prob=self.parameters.crossover_probability,
                    eta=self.parameters.crossover_distribution_index
                ),
                mutation=PM(
                    prob=self.parameters.mutation_probability,
                    eta=self.parameters.mutation_distribution_index
                ),
                eliminate_duplicates=True
            )

            # Termination criterion
            termination = get_termination("n_gen", self.parameters.max_iterations)

            # Run optimization
            res = minimize(
                problem,
                algorithm,
                termination,
                seed=42,
                verbose=False
            )

            logger.info(f"NSGA-II completed. Found {len(res.F)} solutions in Pareto front")

            # Store convergence history
            if hasattr(res, 'history') and res.history:
                for gen_result in res.history:
                    if hasattr(gen_result, 'pop'):
                        objectives = gen_result.pop.get("F")
                        if objectives is not None:
                            self.convergence_history.append(objectives)

            # Select best solution from Pareto front
            best_solution = self._select_best_solution(res.F, res.X, vms, hosts)

            return best_solution

        except Exception as e:
            logger.error(f"Error during NSGA-II optimization: {e}", exc_info=True)
            # Return fallback solution
            return self._create_fallback_solution(vms, hosts)

    def _select_best_solution(self, objectives: np.ndarray, variables: np.ndarray,
                            vms: List[Vm], hosts: List[Host]) -> VmPlacementSolution:
        """
        Select the best solution from the Pareto front using weighted objectives.
        """
        if len(objectives) == 0:
            return self._create_fallback_solution(vms, hosts)

        # Calculate weighted scores for each solution
        weights = np.array([
            self.parameters.weight_power,
            self.parameters.weight_utilization,
            self.parameters.weight_sla
        ])

        # Normalize objectives (lower is better for all)
        normalized_objectives = objectives.copy()

        # Find best solution (lowest weighted score)
        weighted_scores = normalized_objectives @ weights
        best_idx = np.argmin(weighted_scores)

        # Convert back to solution
        best_vars = variables[best_idx]
        solution = self._convert_to_solution(best_vars, vms, hosts)

        logger.info(f"Selected best solution with objectives: {objectives[best_idx]}")
        return solution

    def _convert_to_solution(self, variables: np.ndarray, vms: List[Vm],
                           hosts: List[Host]) -> VmPlacementSolution:
        """Convert pymoo variables back to VmPlacementSolution"""
        solution = VmPlacementSolution()

        for i, vm in enumerate(vms):
            if i < len(variables):
                host_idx = int(variables[i])
                if 0 <= host_idx < len(hosts):
                    host = hosts[host_idx]
                    # Only add if host can accommodate the VM
                    if self._can_host_accommodate_vm(host, vm, solution.get_host_vms_map()):
                        solution.add_mapping(vm, host)

        return solution

    def _can_host_accommodate_vm(self, host: Host, vm: Vm,
                               current_allocations: Dict[Host, List[Vm]]) -> bool:
        """Check if host can accommodate VM given current allocations"""
        # Calculate current usage
        current_vms = current_allocations.get(host, [])
        used_mips = sum(v.mips_demand for v in current_vms)
        used_ram = sum(v.ram_demand for v in current_vms)
        used_bw = sum(v.bw_demand for v in current_vms)
        used_storage = sum(v.storage_demand for v in current_vms)

        # Check if VM can fit
        return (used_mips + vm.mips_demand <= host.mips_capacity and
                used_ram + vm.ram_demand <= host.ram_capacity and
                used_bw + vm.bw_demand <= host.bw_capacity and
                used_storage + vm.storage_demand <= host.storage_capacity)

    def _create_fallback_solution(self, vms: List[Vm], hosts: List[Host]) -> VmPlacementSolution:
        """Create a fallback solution using first-fit strategy"""
        logger.warn("Creating fallback solution using First-Fit strategy")

        solution = VmPlacementSolution()

        for vm in vms:
            # Try to find a suitable host
            for host in hosts:
                if self._can_host_accommodate_vm(host, vm, solution.get_host_vms_map()):
                    solution.add_mapping(vm, host)
                    break

        return solution

    def get_convergence_history(self) -> List[np.ndarray]:
        """Get the convergence history"""
        return self.convergence_history.copy()

    def get_parameters(self) -> NSGA2Parameters:
        """Get algorithm parameters"""
        return self.parameters

    def clear_cache(self):
        """Clear internal caches"""
        self.convergence_history.clear()
        self.best_fitness_history.clear()


class VmPlacementProblem:
    """
    Multi-objective problem definition for VM placement using pymoo.
    Objectives: Power consumption, Resource wastage, SLA violations
    """

    def __init__(self, problem_class, integer_class, vms: List[Vm], hosts: List[Host], params: NSGA2Parameters):
        self.vms = vms
        self.hosts = hosts
        self.params = params

        # Define variables: one integer per VM (host index)
        variables = {}
        for i in range(len(vms)):
            variables[f"x{i}"] = integer_class(bounds=(0, len(hosts) - 1))

        # Initialize as pymoo Problem
        problem_class.__init__(
            self,
            vars=variables,
            n_obj=3,  # Power consumption, resource wastage, SLA violations
            n_constr=0  # No explicit constraints
        )

        # Store bounds for pymoo compatibility
        self._xl = np.array([0] * len(vms))
        self._xu = np.array([len(hosts) - 1] * len(vms))

        # Set pymoo bounds attributes
        self.xl = self._xl
        self.xu = self._xu

    def bounds(self):
        """Return bounds for pymoo compatibility"""
        return self._xl, self._xu

    def has_constraints(self):
        """Return whether the problem has constraints"""
        return False  # We set n_constr=0 in the Problem initialization

    def evaluate(self, X, return_values_of=None, return_as_dictionary=False, **kwargs):
        """Pymoo evaluate method"""
        # Handle the pymoo evaluation interface
        out = {}
        self._evaluate(X, out, **kwargs)

        # Handle return_values_of parameter
        if return_values_of is None:
            return_values_of = ["F"]

        if return_as_dictionary:
            result = {}
            for key in return_values_of:
                if key in out:
                    result[key] = out[key]
            return result
        else:
            # Return as tuple in the order specified
            return tuple(out[key] for key in return_values_of if key in out)

    def _evaluate(self, X: np.ndarray, out: Dict[str, np.ndarray], *args, **kwargs):
        """
        Evaluate solutions.

        Args:
            X: Population variables (n_solutions x n_variables)
            out: Dictionary to store objectives and constraints
        """
        n_solutions = X.shape[0]
        F = np.zeros((n_solutions, 3))

        for i in range(n_solutions):
            solution_vars = X[i]
            solution = self._convert_to_solution(solution_vars)

            # Calculate objectives
            power_consumption = self._calculate_power_consumption(solution)
            resource_wastage = self._calculate_resource_wastage(solution)
            sla_violations = self._calculate_sla_violations(solution)

            F[i, 0] = power_consumption
            F[i, 1] = resource_wastage
            F[i, 2] = sla_violations

        out["F"] = F

    def _convert_to_solution(self, variables: np.ndarray) -> VmPlacementSolution:
        """Convert variables to VmPlacementSolution"""
        solution = VmPlacementSolution()

        for i, vm in enumerate(self.vms):
            if i < len(variables):
                host_idx = int(variables[i])
                if 0 <= host_idx < len(self.hosts):
                    host = self.hosts[host_idx]
                    # Only add valid allocations
                    if self._can_host_accommodate_vm(host, vm, solution.get_host_vms_map()):
                        solution.add_mapping(vm, host)

        return solution

    def _can_host_accommodate_vm(self, host: Host, vm: Vm,
                               current_allocations: Dict[Host, List[Vm]]) -> bool:
        """Check if host can accommodate VM"""
        current_vms = current_allocations.get(host, [])
        used_mips = sum(v.mips_demand for v in current_vms)
        used_ram = sum(v.ram_demand for v in current_vms)
        used_bw = sum(v.bw_demand for v in current_vms)
        used_storage = sum(v.storage_demand for v in current_vms)

        return (used_mips + vm.mips_demand <= host.mips_capacity and
                used_ram + vm.ram_demand <= host.ram_capacity and
                used_bw + vm.bw_demand <= host.bw_capacity and
                used_storage + vm.storage_demand <= host.storage_capacity)

    def _calculate_power_consumption(self, solution: VmPlacementSolution) -> float:
        """Calculate total power consumption"""
        host_vms = solution.get_host_vms_map()
        total_power = 0.0

        for host, vms in host_vms.items():
            if vms:  # Host has VMs allocated
                used_mips = sum(vm.mips_demand for vm in vms)
                utilization = used_mips / host.mips_capacity
                utilization = max(0.0, min(1.0, utilization))
                power = host.power_idle + (host.power_max - host.power_idle) * utilization
                total_power += power
            else:
                total_power += host.power_idle

        return total_power

    def _calculate_resource_wastage(self, solution: VmPlacementSolution) -> float:
        """Calculate resource wastage (0-1, higher is worse)"""
        host_vms = solution.get_host_vms_map()
        total_wastage = 0.0

        for host, vms in host_vms.items():
            if vms:
                used_mips = sum(vm.mips_demand for vm in vms)
                used_ram = sum(vm.ram_demand for vm in vms)
                used_bw = sum(vm.bw_demand for vm in vms)
                used_storage = sum(vm.storage_demand for vm in vms)

                mips_wastage = (host.mips_capacity - used_mips) / host.mips_capacity
                ram_wastage = (host.ram_capacity - used_ram) / host.ram_capacity
                bw_wastage = (host.bw_capacity - used_bw) / host.bw_capacity
                storage_wastage = (host.storage_capacity - used_storage) / host.storage_capacity

                host_wastage = (mips_wastage + ram_wastage + bw_wastage + storage_wastage) / 4.0
                total_wastage += host_wastage

        return total_wastage / len(self.hosts) if self.hosts else 0.0

    def _calculate_sla_violations(self, solution: VmPlacementSolution) -> float:
        """Calculate SLA violations (count of violations)"""
        host_vms = solution.get_host_vms_map()
        violations = 0

        for host, vms in host_vms.items():
            if not vms:
                continue

            used_mips = sum(vm.mips_demand for vm in vms)
            used_ram = sum(vm.ram_demand for vm in vms)
            used_bw = sum(vm.bw_demand for vm in vms)
            used_storage = sum(vm.storage_demand for vm in vms)

            if (used_mips > host.mips_capacity or
                used_ram > host.ram_capacity or
                used_bw > host.bw_capacity or
                used_storage > host.storage_capacity):
                violations += 1

        return violations