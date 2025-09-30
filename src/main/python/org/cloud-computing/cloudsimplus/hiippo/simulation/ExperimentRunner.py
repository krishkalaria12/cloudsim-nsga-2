"""
Thread-safe experiment runner for CloudSimPlus simulations.
Manages complete lifecycle of experiments with proper resource cleanup.

Author: Puneet Chandna
Version: 1.0.0
Since: 2025-07-22
"""

import logging
import time
import threading
from typing import Optional, List, Dict, Any
from concurrent.futures import ThreadPoolExecutor, Future
from datetime import datetime

from .CloudSimPlus import CloudSimPlus, Datacenter, DatacenterBroker, Host, Vm, Cloudlet
from .TestScenarios import TestScenarios
from util.MetricsCollector import MetricsCollector
from util.PerformanceMonitor import PerformanceMonitor
from util.ResultValidator import ResultValidator
from util import ExperimentConfig

logger = logging.getLogger(__name__)


class ExperimentRunner:
    """
    Thread-safe experiment runner for CloudSimPlus simulations.
    """

    # Global experiment tracking
    _global_experiment_counter = 0
    _algorithm_execution_counts = {}
    _stats_lock = threading.RLock()

    # Timeout and retry configuration
    SIMULATION_TIMEOUT_SECONDS = 600  # 10 minutes
    MAX_RETRY_ATTEMPTS = 3
    RETRY_DELAY_MS = 5000

    def __init__(self):
        """Initialize the experiment runner."""
        self.active_simulations: List[CloudSimPlus] = []
        self.simulation_lock = threading.RLock()
        self.closed = False

    def run_experiment(self, algorithm_name: str, scenario_name: str, replication: int):
        """
        Run a complete experiment for the specified algorithm and scenario.

        Args:
            algorithm_name: Name of the algorithm to use
            scenario_name: Name of the test scenario
            replication: Replication number

        Returns:
            Experiment result or None if failed
        """
        self._ensure_not_closed()

        experiment_id = self._increment_experiment_counter()
        logger.info("Starting experiment {} - Algorithm: {}, Scenario: {}, Replication: {}".format(
            experiment_id, algorithm_name, scenario_name, replication))

        # Update algorithm execution count
        with self._stats_lock:
            if algorithm_name not in self._algorithm_execution_counts:
                self._algorithm_execution_counts[algorithm_name] = 0
            self._algorithm_execution_counts[algorithm_name] += 1

        result = None
        attempts = 0

        while attempts < self.MAX_RETRY_ATTEMPTS and result is None:
            attempts += 1
            simulation = None

            try:
                # Check memory
                from util.MemoryManager import MemoryManager
                MemoryManager.check_memory_usage("Pre-experiment {}".format(experiment_id))

                # Initialize random seed
                ExperimentConfig.initialize_random_seed(replication)

                # Create simulation
                simulation = self._create_simulation(experiment_id)

                # Run experiment
                result = self._execute_experiment(simulation, algorithm_name, scenario_name,
                                                replication, experiment_id)

                # Validate result
                if result:
                    ResultValidator.validate_results(result)
                    logger.info("Experiment {} completed successfully".format(experiment_id))

            except Exception as e:
                logger.error("Experiment {} failed on attempt {}/{}: {}".format(
                    experiment_id, attempts, self.MAX_RETRY_ATTEMPTS, str(e)), exc_info=True)

                if attempts < self.MAX_RETRY_ATTEMPTS:
                    self._handle_retry(experiment_id, attempts)

            finally:
                self._cleanup_simulation(simulation)

        # Check memory after experiment
        MemoryManager.check_memory_usage("Post-experiment {}".format(experiment_id))

        return result

    def _create_simulation(self, experiment_id: int) -> CloudSimPlus:
        """Create and register a new simulation instance."""
        simulation = CloudSimPlus()
        with self.simulation_lock:
            self.active_simulations.append(simulation)

        logger.debug("Created CloudSimPlus simulation for experiment {}".format(experiment_id))
        return simulation

    def _execute_experiment(self, simulation: CloudSimPlus, algorithm_name: str,
                          scenario_name: str, replication: int, experiment_id: int):
        """Execute the experiment with the given simulation."""
        start_time = time.time()

        # Create datacenter
        datacenter = self._create_datacenter(simulation, scenario_name, algorithm_name)
        logger.debug("Created datacenter with {} hosts".format(len(datacenter.get_host_list())))

        # Create broker
        broker = self._create_broker(simulation, algorithm_name)
        logger.debug("Created broker for algorithm: {}".format(algorithm_name))

        # Create test scenario
        test_scenario = TestScenarios.create_scenario(scenario_name, 10, 3)  # Default sizes
        if not test_scenario:
            raise ValueError("Failed to create test scenario: {}".format(scenario_name))

        # Create VMs and cloudlets
        vms = self._create_vm_copies(test_scenario.get_vms(), simulation)
        cloudlets = self._create_cloudlet_copies(test_scenario.get_cloudlets(), broker)

        logger.info("Created {} VMs and {} cloudlets for algorithm {}".format(
            len(vms), len(cloudlets), algorithm_name))

        # Submit VMs and cloudlets
        broker.submit_vm_list(vms)
        broker.submit_cloudlet_list(cloudlets)

        # Create metrics collector and performance monitor
        metrics_collector = MetricsCollector()
        performance_monitor = PerformanceMonitor()
        performance_monitor.start_monitoring()

        # Run simulation
        progress_future = self._run_simulation_with_progress(simulation, experiment_id, start_time)

        try:
            # Start simulation
            simulation.run(until=100.0)  # Run for 100 time units

            # Wait for progress monitoring to complete
            self._cancel_progress_task(progress_future)

            # Stop monitoring
            performance_metrics = performance_monitor.stop_monitoring()

            # Collect metrics
            metrics = self._collect_experiment_metrics(
                simulation, broker, datacenter, metrics_collector, performance_metrics)

            # Calculate execution time
            execution_time = time.time() - start_time

            # Force optimization if needed
            self._force_optimization_if_needed(algorithm_name, datacenter)

            # Create result
            return self._create_experiment_result(
                algorithm_name, scenario_name, replication, metrics, execution_time, broker, datacenter)

        except Exception as e:
            self._cancel_progress_task(progress_future)
            raise RuntimeError("Simulation execution failed") from e

    def _create_datacenter(self, simulation: CloudSimPlus, scenario_name: str,
                          algorithm_name: str) -> Datacenter:
        """Create datacenter with appropriate allocation policy."""
        # Create hosts based on scenario
        if "Micro" in scenario_name:
            hosts = [Host(i, 1000.0, 2048, 1000, 50000) for i in range(2)]
        elif "Small" in scenario_name:
            hosts = [Host(i, 2000.0, 4096, 2000, 100000) for i in range(5)]
        else:  # Medium or larger
            hosts = [Host(i, 4000.0, 8192, 4000, 200000) for i in range(10)]

        # Create allocation policy
        allocation_policy = self._create_allocation_policy(algorithm_name, hosts)

        # Create datacenter
        datacenter = Datacenter(simulation, hosts, allocation_policy)
        return datacenter

    def _create_broker(self, simulation: CloudSimPlus, algorithm_name: str) -> DatacenterBroker:
        """Create datacenter broker."""
        return DatacenterBroker(simulation, "{}_Broker".format(algorithm_name))

    def _create_allocation_policy(self, algorithm_name: str, hosts: List[Host]):
        """Create the appropriate allocation policy."""
        if algorithm_name.upper() == "NSGA-II":
            from policy.NSGA2VmAllocationPolicy import NSGA2VmAllocationPolicy
            return NSGA2VmAllocationPolicy()
        elif algorithm_name.upper() == "FIRSTFIT":
            from simulation.CloudSimPlus import FirstFitAllocation
            return FirstFitAllocation(hosts)
        else:
            # Default to FirstFit
            from simulation.CloudSimPlus import FirstFitAllocation
            return FirstFitAllocation(hosts)

    def _create_vm_copies(self, original_vms: List[Vm], simulation: CloudSimPlus) -> List[Vm]:
        """Create copies of VMs to avoid shared state."""
        copies = []
        for original in original_vms:
            copy = Vm(
                id=original.id,
                mips_demand=original.mips_demand,
                ram_demand=original.ram_demand,
                bw_demand=original.bw_demand,
                storage_demand=original.storage_demand,
                pe_count=original.pe_count
            )
            copies.append(copy)
        return copies

    def _create_cloudlet_copies(self, original_cloudlets: List[Cloudlet],
                               broker: DatacenterBroker) -> List[Cloudlet]:
        """Create copies of cloudlets."""
        copies = []
        for original in original_cloudlets:
            copy = Cloudlet(
                id=original.id,
                length=original.length,
                pes_number=original.pes_number,
                file_size=original.file_size,
                output_size=original.output_size
            )
            copies.append(copy)
        return copies

    def _run_simulation_with_progress(self, simulation: CloudSimPlus,
                                    experiment_id: int, start_time: float) -> Optional[Future]:
        """Run simulation with progress tracking."""
        # For simplicity, just run the simulation without complex progress tracking
        return None

    def _cancel_progress_task(self, task: Optional[Future]):
        """Cancel progress tracking task."""
        if task:
            task.cancel()

    def _collect_experiment_metrics(self, simulation: CloudSimPlus, broker: DatacenterBroker,
                                  datacenter: Datacenter, collector: MetricsCollector,
                                  performance_metrics) -> Dict[str, float]:
        """Collect experiment metrics."""
        metrics = {}

        # Resource utilization
        total_cpu_util = 0.0
        total_ram_util = 0.0
        active_hosts = 0

        for host in datacenter.get_host_list():
            if host.get_cpu_utilization() > 0 or host.get_ram_utilization() > 0:
                total_cpu_util += host.get_cpu_utilization()
                total_ram_util += host.get_ram_utilization()
                active_hosts += 1

        metrics['cpu_utilization'] = total_cpu_util / active_hosts if active_hosts > 0 else 0.0
        metrics['ram_utilization'] = total_ram_util / active_hosts if active_hosts > 0 else 0.0

        # Power consumption
        total_power = sum(host.get_power_consumption() for host in datacenter.get_host_list())
        metrics['power_consumption'] = total_power

        # SLA violations (simplified - count failed cloudlets)
        finished_cloudlets = broker.get_cloudlet_finished_list()
        total_cloudlets = len(broker.cloudlet_list)
        failed_cloudlets = total_cloudlets - len(finished_cloudlets)
        metrics['sla_violations'] = failed_cloudlets

        # VM allocation metrics
        vm_created = broker.get_vm_created_list()
        vm_failed = broker.get_vm_failed_list()
        metrics['vm_allocation_success'] = len(vm_created) / (len(vm_created) + len(vm_failed)) if (len(vm_created) + len(vm_failed)) > 0 else 0.0
        metrics['vm_allocated'] = len(vm_created)
        metrics['vm_total'] = len(vm_created) + len(vm_failed)

        # Execution time
        metrics['execution_time'] = performance_metrics.get_execution_time_millis() / 1000.0

        # Convergence iterations (simplified)
        metrics['convergence_iterations'] = 1.0

        return metrics

    def _force_optimization_if_needed(self, algorithm_name: str, datacenter: Datacenter):
        """Force optimization if the algorithm supports it."""
        policy = datacenter.get_vm_allocation_policy()

        if algorithm_name.upper() == "NSGA-II":
            if hasattr(policy, 'force_optimization'):
                logger.info("Forcing final optimization for NSGA-II algorithm")
                policy.force_optimization()

    def _create_experiment_result(self, algorithm_name: str, scenario_name: str,
                                replication: int, metrics: Dict[str, float],
                                execution_time: float, broker: DatacenterBroker,
                                datacenter: Datacenter):
        """Create experiment result object."""
        result = ExperimentResult()
        result.set_algorithm(algorithm_name)
        result.set_scenario(scenario_name)
        result.set_replication(replication)
        result.set_timestamp(datetime.now())

        # Set metrics
        result.set_resource_utilization_cpu(metrics.get('cpu_utilization', 0.0))
        result.set_resource_utilization_ram(metrics.get('ram_utilization', 0.0))
        result.set_power_consumption(metrics.get('power_consumption', 0.0))
        result.set_sla_violations(int(metrics.get('sla_violations', 0)))
        result.set_execution_time(execution_time)
        result.set_vm_allocated(int(metrics.get('vm_allocated', 0)))
        result.set_vm_total(int(metrics.get('vm_total', 0)))
        result.set_convergence_iterations(int(metrics.get('convergence_iterations', 1)))
        result.set_final_fitness(0.0)  # Simplified

        # Set VMs and hosts
        result.set_vms(broker.get_vm_created_list())
        result.set_hosts(datacenter.get_host_list())

        result.set_valid(True)
        result.set_validation_message("Experiment completed successfully")

        return result

    def _cleanup_simulation(self, simulation: Optional[CloudSimPlus]):
        """Clean up simulation resources."""
        if simulation:
            with self.simulation_lock:
                try:
                    self.active_simulations.remove(simulation)
                except ValueError:
                    pass

    def _ensure_not_closed(self):
        """Ensure the runner is not closed."""
        if self.closed:
            raise RuntimeError("ExperimentRunner has been closed")

    def _increment_experiment_counter(self) -> int:
        """Increment and return global experiment counter."""
        with self._stats_lock:
            self._global_experiment_counter += 1
            return self._global_experiment_counter

    def _handle_retry(self, experiment_id: int, attempt: int):
        """Handle retry with delay."""
        logger.info("Retrying experiment {} after {} ms delay".format(
            experiment_id, self.RETRY_DELAY_MS))
        time.sleep(self.RETRY_DELAY_MS / 1000.0)

    @classmethod
    def get_execution_statistics(cls):
        """Get thread-safe execution statistics."""
        with cls._stats_lock:
            return {
                'total_experiments': cls._global_experiment_counter,
                'algorithm_executions': cls._algorithm_execution_counts.copy()
            }

    @classmethod
    def reset_global_counters(cls):
        """Reset global counters."""
        with cls._stats_lock:
            cls._global_experiment_counter = 0
            cls._algorithm_execution_counts.clear()
            logger.info("Global experiment counters reset")

    def close(self):
        """Close the experiment runner and release resources."""
        if self.closed:
            return

        self.closed = True
        logger.info("Closing ExperimentRunner")

        with self.simulation_lock:
            for simulation in self.active_simulations[:]:
                self._cleanup_simulation(simulation)
            self.active_simulations.clear()

        logger.info("ExperimentRunner closed successfully")


class ExperimentResult:
    """Represents the result of an experiment."""

    def __init__(self):
        self.algorithm = ""
        self.scenario = ""
        self.replication = 0
        self.resource_utilization_cpu = 0.0
        self.resource_utilization_ram = 0.0
        self.power_consumption = 0.0
        self.sla_violations = 0
        self.execution_time = 0.0
        self.vm_allocated = 0
        self.vm_total = 0
        self.convergence_iterations = 1
        self.final_fitness = 0.0
        self.timestamp = datetime.now()
        self.experiment_id = ""
        self.vms = []
        self.hosts = []
        self.valid = True
        self.validation_message = ""

    def set_algorithm(self, algorithm: str):
        self.algorithm = algorithm

    def get_algorithm(self) -> str:
        return self.algorithm

    def set_scenario(self, scenario: str):
        self.scenario = scenario

    def get_scenario(self) -> str:
        return self.scenario

    def set_replication(self, replication: int):
        self.replication = replication

    def get_replication(self) -> int:
        return self.replication

    def set_resource_utilization_cpu(self, value: float):
        self.resource_utilization_cpu = value

    def set_resource_utilization_ram(self, float):
        self.resource_utilization_ram = value

    def set_power_consumption(self, value: float):
        self.power_consumption = value

    def set_sla_violations(self, value: int):
        self.sla_violations = value

    def set_execution_time(self, value: float):
        self.execution_time = value

    def set_vm_allocated(self, value: int):
        self.vm_allocated = value

    def set_vm_total(self, value: int):
        self.vm_total = value

    def set_convergence_iterations(self, value: int):
        self.convergence_iterations = value

    def set_final_fitness(self, value: float):
        self.final_fitness = value

    def set_timestamp(self, timestamp: datetime):
        self.timestamp = timestamp

    def set_experiment_id(self, experiment_id: str):
        self.experiment_id = experiment_id

    def set_vms(self, vms: List[Vm]):
        self.vms = vms

    def get_vms(self) -> List[Vm]:
        return self.vms

    def set_hosts(self, hosts: List[Host]):
        self.hosts = hosts

    def get_hosts(self) -> List[Host]:
        return self.hosts

    def set_valid(self, valid: bool):
        self.valid = valid

    def is_failed(self) -> bool:
        return not self.valid

    def set_validation_message(self, message: str):
        self.validation_message = message