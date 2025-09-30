#!/bin/bash
# Run Small Benchmark Scenario
# Small: 600 VMs, 80 Hosts, 2 PlanetLab days

set -e

echo "=========================================="
echo "NSGA-II VM Placement - Small Benchmark"
echo "=========================================="
echo "Scenario: 600 VMs, 80 Hosts, 2 PlanetLab days"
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
RESULTS_DIR="$BENCHMARK_DIR/results/small_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$RESULTS_DIR"

echo "Results will be saved to: $RESULTS_DIR"

# Run benchmarks
echo "Starting benchmark execution..."
./venv/bin/python "$SCRIPT_DIR/benchmark_runner.py" \
    --scenario small \
    --algorithms FirstFit BestFit NSGA-II \
    --repetitions 30 \
    --output-dir "$RESULTS_DIR" \
    --log-level INFO

echo ""
echo "=========================================="
echo "Small Benchmark Completed!"
echo "=========================================="
echo "Results saved to: $RESULTS_DIR"
echo ""
echo "To analyze results, run:"
echo "  ./venv/bin/python $BENCHMARK_DIR/analysis/statistical_analyzer.py --scenario small --results-dir $RESULTS_DIR --create-plots --output-report"