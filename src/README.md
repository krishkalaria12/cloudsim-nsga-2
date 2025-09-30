# Python Cloud Simulation Research Framework

## NSGA-II Multi-objective VM Placement Optimization

This is a Python port of the Java CloudSim Plus research framework, converted to use NSGA-II (Non-dominated Sorting Genetic Algorithm II) for multi-objective virtual machine placement optimization.

## Features

- **Multi-objective Optimization**: Uses NSGA-II to optimize VM placement for power consumption, resource wastage, and SLA violations
- **Modular Architecture**: Clean separation of algorithms, policies, simulation, and analysis components
- **Baseline Comparisons**: Includes FirstFit, BestFit, and Genetic Algorithm baselines
- **Statistical Analysis**: Comprehensive statistical validation and comparison tools
- **Memory Management**: Efficient batch processing and memory management for large-scale experiments
- **Experiment Automation**: Automated experiment execution with multiple scenarios and replications

## Project Structure

```
src2/main/python/org/puneet/cloudsimplus/hiippo/
├── algorithm/           # Optimization algorithms (NSGA-II, parameters, constants)
├── baseline/            # Baseline allocation algorithms (FirstFit, BestFit, GA)
├── exceptions/          # Custom exception classes
├── policy/              # VM allocation policies
├── simulation/          # Cloud simulation framework
├── statistical/         # Statistical analysis tools
└── util/                # Utility classes (CSV, memory, validation, etc.)
```

## Installation

1. Install Python dependencies:
```bash
pip install pymoo simpy numpy pandas matplotlib
```

2. Or install from requirements.txt:
```bash
pip install -r requirements.txt
```

## Usage

### Running Experiments

```bash
# Run the main experiment suite
python -m org.puneet.cloudsimplus.hiippo.App

# Or run from the Python path
cd src2/main/python
python -m org.puneet.cloudsimplus.hiippo.App
```

### Testing Integration

```bash
# Run the integration test
python test_nsga2_integration.py
```

## Key Components

### NSGA-II Implementation
- **NSGA2Optimization**: Main NSGA-II algorithm using pymoo framework
- **NSGA2Parameters**: Configurable parameters for the algorithm
- **NSGA2VmAllocationPolicy**: VM allocation policy using NSGA-II

### Simulation Framework
- **CloudSimPlus**: Simplified discrete event simulation framework
- **Host/Vm/Cloudlet**: Core simulation entities
- **TestScenarios**: Predefined experiment scenarios

### Analysis Tools
- **StatisticalValidator**: Statistical validation of results
- **ComparisonAnalyzer**: Comparison between different algorithms
- **CSVResultsWriter**: Results persistence and analysis

## Objectives

NSGA-II optimizes three conflicting objectives:
1. **Power Consumption** (minimize): Total datacenter power usage
2. **Resource Wastage** (minimize): Unused computational resources
3. **SLA Violations** (minimize): Constraint violations in VM placement

## Configuration

Key parameters can be configured in `NSGA2Parameters`:
- Population size: 30 (default)
- Maximum iterations: 50 (default)
- Crossover probability: 0.8
- Mutation probability: 0.1
- Objective weights: [0.25, 0.60, 0.15] for [power, utilization, SLA]

## Output

Results are saved to `results/` directory:
- `experiment_results.csv`: Raw experimental data
- `summary_statistics.csv`: Statistical summaries
- `comparison_data/`: Charts and comparison data

## Comparison with Java Version

This Python version maintains functional equivalence with the Java implementation while using:
- **pymoo** instead of jMetal for NSGA-II
- **SimPy** instead of CloudSim Plus for simulation
- **Python standard library** for utilities instead of Apache Commons

## Performance

The Python implementation is optimized for:
- Memory efficiency with batch processing
- Parallel experiment execution
- Fast convergence with appropriate parameter tuning
- Comprehensive statistical analysis

## Contributing

This is a research framework for cloud computing optimization studies. Key areas for extension:
- Additional multi-objective algorithms
- New baseline heuristics
- Enhanced statistical analysis
- Cloud-specific constraints and objectives