#!/usr/bin/env python3
"""
Benchmark Runner for NSGA-II VM Placement Optimization

Executes benchmark experiments comparing NSGA-II against baseline algorithms
(FirstFit, BestFit) across different scenarios (Micro, Small, Medium).

This script runs multiple repetitions of each algorithm-scenario combination
and collects comprehensive metrics for statistical analysis.
"""

import sys
import os
import time
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
import json

# Add source and benchmarks directories to path
project_root = os.path.join(os.path.dirname(__file__), '..', '..')
sys.path.insert(0, os.path.join(project_root, 'src', 'main', 'python'))
sys.path.insert(0, project_root)  # For benchmarks module

from org.cloud_computing.cloudsimplus.hiippo.simulation.CloudSimPlus import CloudSimPlus, Host, Vm, Cloudlet
from org.cloud_computing.cloudsimplus.hiippo.simulation.TestScenarios import TestScenarios
from org.cloud_computing.cloudsimplus.hiippo.policy.NSGA2VmAllocationPolicy import NSGA2VmAllocationPolicy
from org.cloud_computing.cloudsimplus.hiippo.policy.BaselineVmAllocationPolicy import BaselineVmAllocationPolicy
from org.cloud_computing.cloudsimplus.hiippo.algorithm.NSGA2Parameters import NSGA2Parameters
from org.cloud_computing.cloudsimplus.hiippo.util.CSVResultsWriter import CSVResultsWriter
from org.cloud_computing.cloudsimplus.hiippo.util.MetricsCollector import MetricsCollector

from benchmarks.scenarios.benchmark_scenarios import (
    ScenarioType, AlgorithmType, BenchmarkScenario,
    get_experiment_config, create_scenario_from_type
)


class BenchmarkRunner:
    """Main benchmark runner class"""

    def __init__(self, output_dir: str = "benchmarks/results"):
        self.output_dir = output_dir
        self.results_writer = CSVResultsWriter()
        self.metrics_collector = MetricsCollector()
        self.logger = logging.getLogger(__name__)

        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)

    def run_benchmark(self, scenario_type: ScenarioType, algorithm: AlgorithmType,
                     repetition: int, random_seed: int = 42) -> Dict[str, Any]:
        """
        Run a single benchmark experiment

        Args:
            scenario_type: Type of scenario (MICRO, SMALL, MEDIUM)
            algorithm: Algorithm to use
            repetition: Repetition number for statistical analysis
            random_seed: Random seed for reproducibility

        Returns:
            Dictionary containing all collected metrics
        """
        start_time = time.time()

        self.logger.info(f"Starting benchmark: {scenario_type.value} - {algorithm.value} - Repetition {repetition}")

        try:
            # Create experiment configuration
            exp_config = get_experiment_config(scenario_type)
            scenario = exp_config.scenario

            # Set random seed for reproducibility
            import random
            import numpy as np
            random.seed(random_seed)
            np.random.seed(random_seed)

            # Create CloudSim Plus simulation
            simulation = CloudSimPlus()
            self.logger.debug("Created CloudSim Plus simulation")

            # Create test scenario
            test_scenario = TestScenarios.create_scenario(
                scenario.type.value.capitalize(),
                scenario.vm_count,
                scenario.host_config.count
            )

            if not test_scenario:
                raise RuntimeError(f"Failed to create test scenario: {scenario.type.value}")

            self.logger.debug(f"Created test scenario with {len(test_scenario.get_hosts())} hosts and {len(test_scenario.get_vms())} VMs")

            # Get the host list for the policy
            host_list = test_scenario.get_hosts()

            # Create allocation policy based on algorithm
            if algorithm == AlgorithmType.NSGA_II:
                # Use NSGA-II parameters from config
                nsga2_params = NSGA2Parameters.create_small_scale()
                # Override with benchmark parameters
                nsga2_params.population_size = exp_config.nsga2_config.population_sizes[0]  # Use first value
                nsga2_params.max_iterations = exp_config.nsga2_config.max_generations[0]   # Use first value
                policy = NSGA2VmAllocationPolicy(nsga2_params)
                # Set the host list for NSGA-II policy
                policy.set_host_list(host_list)
            elif algorithm == AlgorithmType.FIRST_FIT:
                policy = BaselineVmAllocationPolicy.create_first_fit(host_list)
            elif algorithm == AlgorithmType.BEST_FIT:
                policy = BaselineVmAllocationPolicy.create_best_fit(host_list)
            else:
                raise ValueError(f"Unknown algorithm: {algorithm}")

            # Create datacenter
            datacenter = simulation.create_datacenter(
                "BenchmarkDC",
                host_list,
                policy
            )

            # Create broker
            broker = simulation.create_broker("BenchmarkBroker")

            # Submit VMs and cloudlets
            broker.submit_vm_list(test_scenario.get_vms())
            broker.submit_cloudlet_list(test_scenario.get_cloudlets())

            self.logger.debug("Submitted VMs and cloudlets to broker")

            # Run simulation (allocation happens synchronously, no need for long simulation)
            simulation.start()

            # Collect metrics
            metrics = self._collect_metrics(
                simulation, test_scenario, policy, algorithm,
                scenario_type, repetition, random_seed
            )

            # Calculate total runtime
            total_time = time.time() - start_time
            metrics['total_runtime_seconds'] = total_time

            self.logger.info(".2f"
                           f"VMs: {metrics.get('total_vms_allocated', 0)}/{len(test_scenario.get_vms())}")

            return metrics

        except Exception as e:
            self.logger.error(f"Benchmark failed: {scenario_type.value} - {algorithm.value} - Repetition {repetition}: {e}", exc_info=True)
            return {
                'scenario': scenario_type.value,
                'algorithm': algorithm.value,
                'repetition': repetition,
                'random_seed': random_seed,
                'error': str(e),
                'success': False,
                'timestamp': datetime.now().isoformat()
            }

    def _collect_metrics(self, simulation: CloudSimPlus, test_scenario,
                        policy, algorithm: AlgorithmType, scenario_type: ScenarioType,
                        repetition: int, random_seed: int) -> Dict[str, Any]:
        """Collect comprehensive metrics from the simulation"""

        metrics = {
            'scenario': scenario_type.value,
            'algorithm': algorithm.value,
            'repetition': repetition,
            'random_seed': random_seed,
            'success': True,
            'timestamp': datetime.now().isoformat()
        }

        try:
            # Basic counts
            total_vms = len(test_scenario.get_vms())
            total_hosts = len(test_scenario.get_hosts())

            metrics['total_vms'] = total_vms
            metrics['total_hosts'] = total_hosts

            # Allocation success metrics
            allocated_vms = 0
            if hasattr(policy, 'get_vm_host_map'):
                vm_host_map = policy.get_vm_host_map()
                allocated_vms = len(vm_host_map)
            elif hasattr(policy, 'vm_host_map'):
                allocated_vms = len(policy.vm_host_map)

            metrics['total_vms_allocated'] = allocated_vms
            metrics['allocation_success_rate'] = allocated_vms / total_vms if total_vms > 0 else 0

            # Host utilization metrics
            active_hosts = 0
            total_energy = 0.0
            total_cpu_utilization = 0.0

            # Get hosts from datacenter (these are the ones that were actually modified during allocation)
            datacenter_hosts = simulation.datacenters[0].get_host_list() if simulation.datacenters else test_scenario.get_hosts()

            for host in datacenter_hosts:
                cpu_util = host.get_cpu_utilization()
                if cpu_util > 0.01:  # Consider host active if utilization > 1%
                    active_hosts += 1

                # Energy calculation (simplified - assume 1 hour operation for kWh)
                # Power consumption in Watts * 1 hour / 1000 = kWh
                energy = (host.get_power_consumption() * 1.0) / 1000.0  # kWh for 1 hour
                total_energy += energy
                total_cpu_utilization += cpu_util

            metrics['active_host_count'] = active_hosts
            metrics['avg_host_utilization'] = total_cpu_utilization / total_hosts if total_hosts > 0 else 0
            metrics['energy_consumption_kwh'] = total_energy

            # SLA metrics (simplified - would need more sophisticated tracking)
            sla_violations = 0
            sla_time_above_threshold = 0.0

            # For now, use a simple heuristic: SLA violation if host utilization > 90%
            for host in datacenter_hosts:
                if host.get_cpu_utilization() > 0.9:
                    sla_violations += 1
                    sla_time_above_threshold += simulation.now  # Simplified

            metrics['sla_violations'] = sla_violations
            metrics['sla_time_above_threshold'] = sla_time_above_threshold

            # Migration metrics (simplified - would need migration tracking)
            metrics['migration_count'] = 0  # Not implemented yet

            # Algorithm-specific metrics
            if algorithm == AlgorithmType.NSGA_II and hasattr(policy, 'convergence_iterations'):
                metrics['optimization_time'] = getattr(policy, 'optimization_time', 0.0)
                metrics['convergence_iterations'] = getattr(policy, 'convergence_iterations', 0)
                metrics['pareto_front_size'] = getattr(policy, 'best_fitness', 0)  # Simplified
            else:
                metrics['optimization_time'] = 0.0
                metrics['convergence_iterations'] = 0
                metrics['pareto_front_size'] = 0

        except Exception as e:
            self.logger.error(f"Error collecting metrics: {e}", exc_info=True)
            metrics['metrics_collection_error'] = str(e)

        return metrics

    def run_scenario_benchmarks(self, scenario_type: ScenarioType,
                              algorithms: List[AlgorithmType] = None,
                              repetitions: int = 5) -> List[Dict[str, Any]]:
        """
        Run all benchmarks for a specific scenario

        Args:
            scenario_type: Scenario to benchmark
            algorithms: List of algorithms to test (default: all)
            repetitions: Number of repetitions per algorithm

        Returns:
            List of all results
        """
        if algorithms is None:
            algorithms = [AlgorithmType.FIRST_FIT, AlgorithmType.BEST_FIT, AlgorithmType.NSGA_II]

        exp_config = get_experiment_config(scenario_type)
        all_results = []

        self.logger.info(f"Starting benchmark suite for scenario: {scenario_type.value}")
        self.logger.info(f"Algorithms: {[a.value for a in algorithms]}")
        self.logger.info(f"Repetitions per algorithm: {repetitions}")

        total_experiments = len(algorithms) * repetitions
        completed = 0

        for algorithm in algorithms:
            self.logger.info(f"Running benchmarks for algorithm: {algorithm.value}")

            for rep in range(repetitions):
                random_seed = exp_config.random_seeds[rep] if rep < len(exp_config.random_seeds) else rep + 42

                result = self.run_benchmark(scenario_type, algorithm, rep, random_seed)
                all_results.append(result)

                # Save intermediate results
                self._save_results_incremental(all_results)

                completed += 1
                self.logger.info(f"Progress: {completed}/{total_experiments} experiments completed")

        self.logger.info(f"Benchmark suite completed for scenario: {scenario_type.value}")
        return all_results

    def _save_results_incremental(self, results: List[Dict[str, Any]]):
        """Save results incrementally to avoid data loss"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"benchmark_results_{timestamp}.json"
            filepath = os.path.join(self.output_dir, filename)

            with open(filepath, 'w') as f:
                json.dump(results, f, indent=2, default=str)

            self.logger.debug(f"Saved intermediate results to {filepath}")
        except Exception as e:
            self.logger.error(f"Failed to save intermediate results: {e}")


def main():
    """Main function for command-line execution"""
    import argparse

    parser = argparse.ArgumentParser(description="Run NSGA-II VM Placement Benchmarks")
    parser.add_argument("--scenario", choices=["micro", "small", "medium"],
                       default="micro", help="Benchmark scenario to run")
    parser.add_argument("--algorithms", nargs="+",
                       choices=["FirstFit", "BestFit", "NSGA-II"],
                       default=["FirstFit", "BestFit", "NSGA-II"],
                       help="Algorithms to benchmark")
    parser.add_argument("--repetitions", type=int, default=5,
                       help="Number of repetitions per algorithm")
    parser.add_argument("--output-dir", default="benchmarks/results",
                       help="Output directory for results")
    parser.add_argument("--log-level", choices=["DEBUG", "INFO", "WARNING", "ERROR"],
                       default="INFO", help="Logging level")

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Convert string arguments to enums
    scenario_type = ScenarioType(args.scenario)
    algorithms = [AlgorithmType(alg) for alg in args.algorithms]

    # Run benchmarks
    runner = BenchmarkRunner(args.output_dir)
    results = runner.run_scenario_benchmarks(scenario_type, algorithms, args.repetitions)

    # Save final results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    final_filename = f"final_results_{scenario_type.value}_{timestamp}.json"
    final_filepath = os.path.join(args.output_dir, final_filename)

    with open(final_filepath, 'w') as f:
        json.dump(results, f, indent=2, default=str)

    print(f"\nBenchmark completed! Results saved to: {final_filepath}")

    # Print summary
    successful = sum(1 for r in results if r.get('success', False))
    total = len(results)
    print(f"Summary: {successful}/{total} experiments successful")


if __name__ == "__main__":
    main()