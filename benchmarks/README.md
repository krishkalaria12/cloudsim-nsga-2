# NSGA-II VM Placement Optimization Benchmarks

This directory contains comprehensive benchmarks for evaluating the NSGA-II multi-objective VM placement optimization algorithm against baseline algorithms (FirstFit, BestFit) in CloudSim Plus.

## Overview

The benchmark suite evaluates three algorithms across three scenarios with statistical rigor suitable for academic research and assignment submission.

### Algorithms Compared
- **FirstFit**: Baseline first-fit allocation policy
- **BestFit**: Baseline best-fit allocation policy
- **NSGA-II**: Multi-objective optimization (energy consumption, resource wastage, SLA violations)

### Benchmark Scenarios

| Scenario | VMs | Hosts | PlanetLab Days | Description |
|----------|-----|-------|----------------|-------------|
| **Micro** | 150 | 20 | 1 | Quick validation, suitable for development |
| **Small** | 600 | 80 | 2 | Balanced evaluation scenario |
| **Medium** | 1200 | 150 | 3 | Large-scale performance evaluation |

## Objectives and Metrics

### NSGA-II Objectives
1. **Minimize Energy Consumption** (kWh): Total datacenter power consumption
2. **Minimize Resource Wastage**: Fragmentation and inefficient resource utilization
3. **Minimize SLA Violations**: Service level agreement breaches

### Reported Metrics
- **Energy Consumption** (kWh): Total and per-host energy usage
- **Host Utilization**: Average CPU utilization across active hosts
- **Active Host Count**: Number of hosts with running VMs
- **SLA Violations**: Count and time above threshold
- **Allocation Success Rate**: Percentage of VMs successfully placed
- **Optimization Time**: Algorithm execution time (NSGA-II only)
- **Pareto Front Size**: Number of non-dominated solutions (NSGA-II only)

## Quick Start

### Prerequisites
```bash
# Ensure Python virtual environment is set up
./venv/bin/pip install pymoo simpy numpy pandas matplotlib psutil
```

### Run Micro Benchmark (Recommended for testing)
```bash
# From project root directory
./benchmarks/scripts/run_micro.sh
```

### Run All Benchmarks
```bash
./benchmarks/scripts/run_small.sh
./benchmarks/scripts/run_medium.sh
```

### Custom Benchmark Run
```bash
# Run specific scenario with custom parameters
./venv/bin/python benchmarks/scripts/benchmark_runner.py \
    --scenario micro \
    --algorithms FirstFit BestFit NSGA-II \
    --repetitions 30 \
    --output-dir benchmarks/results/custom_run
```

## Results Analysis

### Generate Statistical Analysis and Plots
```bash
# Analyze micro benchmark results
./venv/bin/python benchmarks/analysis/statistical_analyzer.py \
    --scenario micro \
    --create-plots \
    --output-report
```

### Analysis Output
- **Statistical Report**: Mann-Whitney U tests, confidence intervals, effect sizes
- **Box Plots**: Energy consumption, SLA violations, host utilization
- **Bar Charts**: Algorithm performance comparisons
- **JSON Results**: Raw data for further analysis

## NSGA-II Parameters

The benchmarks use the following NSGA-II configuration:

| Parameter | Values | Description |
|-----------|--------|-------------|
| Population Size | 100, 200 | Solutions per generation |
| Max Generations | 100, 200 | Algorithm iterations |
| Crossover Probability | 0.9 | SBX crossover rate |
| Mutation Probability | 1/L | Polynomial mutation (L = number of variables) |
| Distribution Indices | η_c=15, η_m=20 | Genetic operator parameters |

## Statistical Methodology

### Tests Performed
- **Mann-Whitney U Test**: Non-parametric comparison between algorithms
- **Confidence Intervals**: 95% confidence for mean differences
- **Effect Size**: Standardized measure of algorithm differences
- **Multiple Comparison Correction**: Bonferroni correction for multiple tests

### Significance Thresholds
- **α = 0.05**: Statistical significance level
- **Effect Size**: Small (0.2), Medium (0.5), Large (0.8)

## File Structure

```
benchmarks/
├── scenarios/
│   └── benchmark_scenarios.py    # Scenario configurations
├── scripts/
│   ├── benchmark_runner.py       # Main benchmark execution
│   ├── run_micro.sh             # Micro benchmark script
│   ├── run_small.sh             # Small benchmark script
│   └── run_medium.sh            # Medium benchmark script
├── analysis/
│   └── statistical_analyzer.py   # Statistical analysis and plotting
├── results/                      # Output directory (created automatically)
│   ├── plots/                   # Generated visualizations
│   ├── *.json                   # Raw results and analysis
│   └── *.csv                    # CSV exports
└── README.md                    # This file
```

## Output Files

### Results Directory Structure
```
results/
├── micro_20241201_143000/          # Timestamped results directory
│   ├── final_results_micro_*.json  # Complete benchmark results
│   ├── benchmark_results_*.json    # Intermediate results
│   ├── analysis_micro_*.json       # Statistical analysis
│   └── plots/                      # Visualizations
│       ├── energy_comparison_micro.png
│       ├── sla_comparison_micro.png
│       ├── utilization_comparison_micro.png
│       └── allocation_success_micro.png
```

### Result JSON Structure
```json
{
  "scenario": "micro",
  "algorithm": "NSGA-II",
  "repetition": 0,
  "random_seed": 42,
  "energy_consumption_kwh": 1250.5,
  "avg_host_utilization": 0.75,
  "active_host_count": 15,
  "sla_violations": 2,
  "allocation_success_rate": 0.98,
  "optimization_time": 2.34,
  "pareto_front_size": 45,
  "total_runtime_seconds": 15.67
}
```

## Reproducibility

### Random Seeds
- **Base Seed**: 42 for reproducibility
- **Repetition Seeds**: 42, 43, 44, ... (one per repetition)
- **PlanetLab Days**: 1, 2, 3 (configurable per scenario)

### Environment
- **Python**: 3.8+ (tested on 3.13)
- **CloudSim Plus**: Python implementation (simpy-based)
- **Dependencies**: pymoo, simpy, numpy, pandas, matplotlib, psutil

## Troubleshooting

### Common Issues

**Import Errors:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # or use ./venv/bin/python directly

# Install missing dependencies
./venv/bin/pip install pymoo simpy numpy pandas matplotlib psutil
```

**Memory Issues (Large Scenarios):**
```bash
# Reduce repetitions for memory-constrained systems
./benchmarks/scripts/run_medium.sh --repetitions 10
```

**Slow Execution:**
- Micro scenario: ~5-10 minutes
- Small scenario: ~20-30 minutes
- Medium scenario: ~45-60 minutes

### Performance Optimization
- Use SSD storage for results
- Increase system RAM for large scenarios
- Run benchmarks during off-peak hours
- Consider parallel execution for multiple scenarios

## Academic Usage

This benchmark suite is designed for the assignment "Multiobjective NSGA-II-based VMP optimization using CloudSim in CDC". The results provide:

- **Rigorous Comparison**: Statistical significance testing
- **Comprehensive Metrics**: Energy, SLA, resource utilization
- **Reproducible Results**: Fixed seeds and configurations
- **Visual Evidence**: Plots for presentations and reports
- **Research Quality**: 30 repetitions per algorithm for confidence

## Contributing

To add new algorithms or scenarios:

1. Update `benchmark_scenarios.py` with new configurations
2. Add algorithm implementation in the policy package
3. Update `benchmark_runner.py` to handle new algorithms
4. Add statistical tests in `statistical_analyzer.py`
5. Update run scripts and documentation

## Citation

If using these benchmarks in academic work, please cite:

```
NSGA-II Multi-objective VM Placement Optimization Benchmarks
Python CloudSim Plus Implementation
2024
```