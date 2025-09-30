#!/bin/bash
# Run Micro Benchmark Scenario
# Micro: 150 VMs, 20 Hosts, 1 PlanetLab day

set -e

echo "=========================================="
echo "NSGA-II VM Placement - Micro Benchmark"
echo "=========================================="
echo "Scenario: 150 VMs, 20 Hosts, 1 PlanetLab day"
echo "Algorithms: FirstFit, BestFit, NSGA-II"
echo "Repetitions: 30 per algorithm"
echo "=========================================="

# Set script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BENCHMARK_DIR="$(dirname "$SCRIPT_DIR")"
PROJECT_ROOT="$(dirname "$BENCHMARK_DIR")"

# Ensure we're in the project root
cd "$PROJECT_ROOT"

# Create results directory
RESULTS_DIR="$BENCHMARK_DIR/results/micro_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$RESULTS_DIR"

echo "Results will be saved to: $RESULTS_DIR"

# Run benchmarks
echo "Starting benchmark execution..."
./venv/bin/python "$SCRIPT_DIR/benchmark_runner.py" \
    --scenario micro \
    --algorithms FirstFit BestFit NSGA-II \
    --repetitions 30 \
    --output-dir "$RESULTS_DIR" \
    --log-level INFO

echo ""
echo "=========================================="
echo "Micro Benchmark Completed!"
echo "=========================================="
echo "Results saved to: $RESULTS_DIR"
echo ""
echo "To analyze results, run:"
echo "  ./venv/bin/python $BENCHMARK_DIR/analysis/statistical_analyzer.py --scenario micro --results-dir $RESULTS_DIR --create-plots --output-report"