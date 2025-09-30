"""
Benchmark Scenarios Configuration for NSGA-II VM Placement Optimization

This module defines the benchmark scenarios for evaluating NSGA-II performance
against baseline algorithms (FirstFit, BestFit) in CloudSim Plus.

Scenarios follow the specification for "Multiobjective NSGA-II-based VMP optimization
using CloudSim in CDC" assignment.
"""

from dataclasses import dataclass
from typing import List, Dict, Any
from enum import Enum


class ScenarioType(Enum):
    """Benchmark scenario types"""
    MICRO = "micro"
    SMALL = "small"
    MEDIUM = "medium"


class AlgorithmType(Enum):
    """Algorithm types for benchmarking"""
    FIRST_FIT = "FirstFit"
    BEST_FIT = "BestFit"
    NSGA_II = "NSGA-II"


@dataclass
class HostConfig:
    """Host configuration for benchmark scenarios"""
    count: int
    mips_capacity: float = 2000.0  # MIPS
    ram_capacity: int = 4096  # MB
    bw_capacity: int = 1000  # Mbps
    storage_capacity: int = 100000  # MB
    pe_count: int = 2

    # Power model (linear)
    power_idle: float = 100.0  # Watts
    power_max: float = 250.0   # Watts


@dataclass
class VmConfig:
    """VM configuration template"""
    mips_range: tuple = (500, 2000)  # MIPS range
    ram_range: tuple = (512, 2048)  # MB range
    bw_range: tuple = (100, 500)    # Mbps range
    storage_range: tuple = (1000, 5000)  # MB range
    pe_count: int = 1


@dataclass
class PlanetLabConfig:
    """PlanetLab utilization model configuration"""
    trace_days: List[int] = None  # List of trace days to use
    base_path: str = "data/planetlab"  # Path to PlanetLab traces

    def __post_init__(self):
        if self.trace_days is None:
            self.trace_days = [1, 2, 3]  # Default trace days


@dataclass
class NSGA2Config:
    """NSGA-II algorithm parameters for benchmarking"""
    population_sizes: List[int] = None
    max_generations: List[int] = None
    crossover_probability: float = 0.9
    mutation_probability: float = None  # Will be set to 1/L where L is number of variables
    mutation_distribution_index: float = 20.0
    crossover_distribution_index: float = 15.0

    def __post_init__(self):
        if self.population_sizes is None:
            self.population_sizes = [100, 200]
        if self.max_generations is None:
            self.max_generations = [100, 200]


@dataclass
class BenchmarkScenario:
    """Complete benchmark scenario configuration"""
    name: str
    type: ScenarioType
    vm_count: int
    host_config: HostConfig
    vm_config: VmConfig
    planetlab_config: PlanetLabConfig
    simulation_duration: float = 86400.0  # 24 hours in seconds
    repetitions: int = 30  # Statistical confidence

    def __post_init__(self):
        """Set default values based on scenario type"""
        if self.type == ScenarioType.MICRO:
            # Micro: 150 VMs, 20 Hosts, 1 DC, 1 PlanetLab day
            self.vm_count = 150
            self.host_config.count = 20
            self.planetlab_config.trace_days = [1]
        elif self.type == ScenarioType.SMALL:
            # Small: 600 VMs, 80 Hosts, 1-2 DCs, 2 PlanetLab days
            self.vm_count = 600
            self.host_config.count = 80
            self.planetlab_config.trace_days = [1, 2]
        elif self.type == ScenarioType.MEDIUM:
            # Medium: 1200 VMs, 150 Hosts, 2 DCs, 3 PlanetLab days
            self.vm_count = 1200
            self.host_config.count = 150
            self.planetlab_config.trace_days = [1, 2, 3]


@dataclass
class ExperimentConfig:
    """Complete experiment configuration"""
    scenario: BenchmarkScenario
    algorithms: List[AlgorithmType]
    nsga2_config: NSGA2Config
    random_seeds: List[int] = None
    output_directory: str = "benchmarks/results"

    def __post_init__(self):
        if self.random_seeds is None:
            # Generate seeds for reproducible results
            self.random_seeds = list(range(42, 42 + self.scenario.repetitions))


# Predefined benchmark scenarios
MICRO_SCENARIO = BenchmarkScenario(
    name="Micro Benchmark",
    type=ScenarioType.MICRO,
    vm_count=150,
    host_config=HostConfig(count=20),
    vm_config=VmConfig(),
    planetlab_config=PlanetLabConfig(trace_days=[1])
)

SMALL_SCENARIO = BenchmarkScenario(
    name="Small Benchmark",
    type=ScenarioType.SMALL,
    vm_count=600,
    host_config=HostConfig(count=80),
    vm_config=VmConfig(),
    planetlab_config=PlanetLabConfig(trace_days=[1, 2])
)

MEDIUM_SCENARIO = BenchmarkScenario(
    name="Medium Benchmark",
    type=ScenarioType.MEDIUM,
    vm_count=1200,
    host_config=HostConfig(count=150),
    vm_config=VmConfig(),
    planetlab_config=PlanetLabConfig(trace_days=[1, 2, 3])
)

# Default NSGA-II configuration
DEFAULT_NSGA2_CONFIG = NSGA2Config()

# Complete experiment configurations
EXPERIMENTS = {
    ScenarioType.MICRO: ExperimentConfig(
        scenario=MICRO_SCENARIO,
        algorithms=[AlgorithmType.FIRST_FIT, AlgorithmType.BEST_FIT, AlgorithmType.NSGA_II],
        nsga2_config=DEFAULT_NSGA2_CONFIG
    ),
    ScenarioType.SMALL: ExperimentConfig(
        scenario=SMALL_SCENARIO,
        algorithms=[AlgorithmType.FIRST_FIT, AlgorithmType.BEST_FIT, AlgorithmType.NSGA_II],
        nsga2_config=DEFAULT_NSGA2_CONFIG
    ),
    ScenarioType.MEDIUM: ExperimentConfig(
        scenario=MEDIUM_SCENARIO,
        algorithms=[AlgorithmType.FIRST_FIT, AlgorithmType.BEST_FIT, AlgorithmType.NSGA_II],
        nsga2_config=DEFAULT_NSGA2_CONFIG
    )
}


def get_experiment_config(scenario_type: ScenarioType) -> ExperimentConfig:
    """Get experiment configuration for a scenario type"""
    return EXPERIMENTS[scenario_type]


def get_all_scenarios() -> List[ScenarioType]:
    """Get all available scenario types"""
    return list(ScenarioType)


def create_scenario_from_type(scenario_type: ScenarioType) -> BenchmarkScenario:
    """Create a benchmark scenario from type"""
    if scenario_type == ScenarioType.MICRO:
        return MICRO_SCENARIO
    elif scenario_type == ScenarioType.SMALL:
        return SMALL_SCENARIO
    elif scenario_type == ScenarioType.MEDIUM:
        return MEDIUM_SCENARIO
    else:
        raise ValueError(f"Unknown scenario type: {scenario_type}")


# Benchmark metrics to collect
BENCHMARK_METRICS = [
    "energy_consumption_kwh",  # Total energy in kWh
    "avg_host_utilization",    # Average host CPU utilization (0-1)
    "active_host_count",       # Number of active hosts
    "sla_violations",          # SLA violations count
    "sla_time_above_threshold", # SLA time above threshold
    "migration_count",         # Number of VM migrations
    "optimization_time",       # Time taken for optimization (seconds)
    "pareto_front_size",       # Size of Pareto front (NSGA-II only)
    "total_vms_allocated",     # Total VMs successfully allocated
    "allocation_success_rate", # Success rate (0-1)
]

# Statistical analysis configuration
STATISTICAL_CONFIG = {
    "confidence_level": 0.95,
    "test_type": "mann_whitney_u",  # Non-parametric test
    "multiple_comparison_correction": "bonferroni"
}