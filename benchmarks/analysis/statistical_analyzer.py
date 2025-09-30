#!/usr/bin/env python3
"""
Statistical Analysis for NSGA-II Benchmark Results

Performs statistical analysis and comparisons between algorithms:
- Non-parametric tests (Mann-Whitney U) for significance testing
- Confidence intervals and effect sizes
- Multiple comparison corrections
- Summary statistics and visualizations
"""

import sys
import os
import json
import logging
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@dataclass
class StatisticalResult:
    """Result of statistical comparison between two algorithms"""
    algorithm_a: str
    algorithm_b: str
    metric: str
    n_a: int
    n_b: int
    mean_a: float
    mean_b: float
    std_a: float
    std_b: float
    statistic: float
    p_value: float
    effect_size: float
    significant: bool
    confidence_interval: Tuple[float, float]


class StatisticalAnalyzer:
    """Performs comprehensive statistical analysis of benchmark results"""

    def __init__(self, results_dir: str = "benchmarks/results"):
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(exist_ok=True)

        # Statistical test configuration
        self.confidence_level = 0.95
        self.alpha = 1 - self.confidence_level
        self.test_name = "mann_whitney_u"  # Non-parametric test

        # Multiple comparison correction
        self.correction_method = "bonferroni"

    def load_results(self, scenario: str) -> pd.DataFrame:
        """Load benchmark results for a specific scenario"""
        # First, try to find results directly in the specified directory
        result_files = list(self.results_dir.glob(f"final_results_{scenario}_*.json"))

        # If no files found directly, look in subdirectories (timestamped result directories)
        if not result_files:
            for subdir in self.results_dir.iterdir():
                if subdir.is_dir() and scenario in subdir.name:
                    result_files.extend(list(subdir.glob(f"final_results_{scenario}_*.json")))

        if not result_files:
            raise FileNotFoundError(f"No results found for scenario: {scenario} in {self.results_dir}")

        # Use the most recent file
        latest_file = max(result_files, key=lambda f: f.stat().st_mtime)

        logger.info(f"Loading results from: {latest_file}")

        with open(latest_file, 'r') as f:
            data = json.load(f)

        # Convert to DataFrame
        df = pd.DataFrame(data)

        # Filter successful experiments only
        successful_df = df[df['success'] == True].copy()

        if len(successful_df) == 0:
            logger.warning(f"No successful experiments found in {latest_file}")
            return pd.DataFrame()

        logger.info(f"Loaded {len(successful_df)} successful experiments out of {len(df)} total")

        return successful_df

    def analyze_scenario(self, scenario: str) -> Dict[str, Any]:
        """Perform complete statistical analysis for a scenario"""
        logger.info(f"Analyzing scenario: {scenario}")

        # Load results
        df = self.load_results(scenario)
        if df.empty:
            return {"error": f"No data available for scenario {scenario}"}

        # Summary statistics
        summary_stats = self._compute_summary_statistics(df)

        # Statistical comparisons
        comparisons = self._perform_statistical_comparisons(df)

        # Save analysis results
        analysis_results = {
            "scenario": scenario,
            "timestamp": pd.Timestamp.now().isoformat(),
            "summary_statistics": summary_stats,
            "statistical_comparisons": comparisons,
            "total_experiments": len(df),
            "algorithms_tested": df['algorithm'].unique().tolist()
        }

        # Save to file
        output_file = self.results_dir / f"analysis_{scenario}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w') as f:
            json.dump(analysis_results, f, indent=2, default=str)

        logger.info(f"Analysis saved to: {output_file}")

        return analysis_results

    def _compute_summary_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Compute summary statistics for each algorithm and metric"""
        metrics = [
            'energy_consumption_kwh', 'avg_host_utilization', 'active_host_count',
            'sla_violations', 'allocation_success_rate', 'optimization_time'
        ]

        summary = {}

        for algorithm in df['algorithm'].unique():
            algo_data = df[df['algorithm'] == algorithm]
            summary[algorithm] = {}

            for metric in metrics:
                if metric in algo_data.columns:
                    values = algo_data[metric].dropna()
                    if len(values) > 0:
                        summary[algorithm][metric] = {
                            "count": len(values),
                            "mean": float(values.mean()),
                            "std": float(values.std()),
                            "min": float(values.min()),
                            "max": float(values.max()),
                            "median": float(values.median()),
                            "q25": float(values.quantile(0.25)),
                            "q75": float(values.quantile(0.75))
                        }

        return summary

    def _perform_statistical_comparisons(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Perform statistical comparisons between algorithms"""
        algorithms = df['algorithm'].unique()
        comparisons = []

        metrics_to_compare = [
            'energy_consumption_kwh', 'avg_host_utilization',
            'sla_violations', 'allocation_success_rate'
        ]

        # Perform pairwise comparisons
        for i, algo_a in enumerate(algorithms):
            for algo_b in algorithms[i+1:]:
                for metric in metrics_to_compare:
                    if metric not in df.columns:
                        continue

                    # Get data for both algorithms
                    data_a = df[(df['algorithm'] == algo_a) & df[metric].notna()][metric]
                    data_b = df[(df['algorithm'] == algo_b) & df[metric].notna()][metric]

                    if len(data_a) < 3 or len(data_b) < 3:
                        logger.warning(f"Insufficient data for {algo_a} vs {algo_b} on {metric}")
                        continue

                    # Perform Mann-Whitney U test (non-parametric)
                    try:
                        statistic, p_value = stats.mannwhitneyu(data_a, data_b, alternative='two-sided')

                        # Calculate effect size (r = Z / sqrt(N))
                        n_a, n_b = len(data_a), len(data_b)
                        z_score = stats.norm.ppf(p_value / 2) if p_value > 0 else 0
                        effect_size = abs(z_score) / np.sqrt(n_a + n_b)

                        # Determine significance
                        significant = p_value < self.alpha

                        # Calculate confidence interval for mean difference
                        mean_diff = data_a.mean() - data_b.mean()
                        se_diff = np.sqrt(data_a.var()/n_a + data_b.var()/n_b)
                        t_critical = stats.t.ppf(1 - self.alpha/2, min(n_a, n_b) - 1)
                        ci_lower = mean_diff - t_critical * se_diff
                        ci_upper = mean_diff + t_critical * se_diff

                        comparison = StatisticalResult(
                            algorithm_a=algo_a,
                            algorithm_b=algo_b,
                            metric=metric,
                            n_a=n_a,
                            n_b=n_b,
                            mean_a=float(data_a.mean()),
                            mean_b=float(data_b.mean()),
                            std_a=float(data_a.std()),
                            std_b=float(data_b.std()),
                            statistic=float(statistic),
                            p_value=float(p_value),
                            effect_size=float(effect_size),
                            significant=significant,
                            confidence_interval=(float(ci_lower), float(ci_upper))
                        )

                        comparisons.append({
                            "algorithm_a": comparison.algorithm_a,
                            "algorithm_b": comparison.algorithm_b,
                            "metric": comparison.metric,
                            "n_a": comparison.n_a,
                            "n_b": comparison.n_b,
                            "mean_a": comparison.mean_a,
                            "mean_b": comparison.mean_b,
                            "std_a": comparison.std_a,
                            "std_b": comparison.std_b,
                            "statistic": comparison.statistic,
                            "p_value": comparison.p_value,
                            "effect_size": comparison.effect_size,
                            "significant": comparison.significant,
                            "confidence_interval": comparison.confidence_interval,
                            "test_used": self.test_name
                        })

                    except Exception as e:
                        logger.error(f"Error in statistical test {algo_a} vs {algo_b} on {metric}: {e}")

        # Apply multiple comparison correction if needed
        if len(comparisons) > 1:
            self._apply_multiple_comparison_correction(comparisons)

        return comparisons

    def _apply_multiple_comparison_correction(self, comparisons: List[Dict[str, Any]]):
        """Apply multiple comparison correction to p-values"""
        if self.correction_method == "bonferroni":
            num_comparisons = len(comparisons)
            for comp in comparisons:
                comp["p_value_corrected"] = min(comp["p_value"] * num_comparisons, 1.0)
                comp["significant_corrected"] = comp["p_value_corrected"] < self.alpha

    def generate_report(self, scenario: str) -> str:
        """Generate a comprehensive analysis report"""
        analysis = self.analyze_scenario(scenario)

        if "error" in analysis:
            return f"Error: {analysis['error']}"

        report = []
        report.append(f"# Statistical Analysis Report - {scenario.upper()}")
        report.append(f"Generated: {analysis['timestamp']}")
        report.append(f"Total Experiments: {analysis['total_experiments']}")
        report.append(f"Algorithms Tested: {', '.join(analysis['algorithms_tested'])}")
        report.append("")

        # Summary statistics
        report.append("## Summary Statistics")
        for algorithm, metrics in analysis['summary_statistics'].items():
            report.append(f"### {algorithm}")
            for metric, stats in metrics.items():
                report.append(f"- **{metric}**: {stats['mean']:.3f} ± {stats['std']:.3f} "
                            f"(min: {stats['min']:.3f}, max: {stats['max']:.3f})")
            report.append("")

        # Statistical comparisons
        report.append("## Statistical Comparisons")
        report.append(f"Test: {self.test_name}, α = {self.alpha}")
        report.append("")

        significant_findings = []
        for comp in analysis['statistical_comparisons']:
            if comp['significant']:
                significant_findings.append(comp)

        if significant_findings:
            report.append("### Significant Differences Found:")
            for comp in significant_findings:
                better_algo = comp['algorithm_a'] if comp['mean_a'] < comp['mean_b'] else comp['algorithm_b']
                metric_name = comp['metric'].replace('_', ' ').title()
                report.append(f"- **{metric_name}**: {comp['algorithm_a']} vs {comp['algorithm_b']} "
                            ".4f")
        else:
            report.append("No statistically significant differences found.")

        return "\n".join(report)


def create_visualizations(scenario: str, results_dir: str = "benchmarks/results"):
    """Create visualizations for benchmark results"""
    analyzer = StatisticalAnalyzer(results_dir)

    try:
        df = analyzer.load_results(scenario)
        if df.empty:
            logger.error(f"No data available for visualizations: {scenario}")
            return

        # Create plots directory
        plots_dir = Path(results_dir) / "plots"
        plots_dir.mkdir(exist_ok=True)

        # Set style
        plt.style.use('default')
        sns.set_palette("husl")

        # 1. Energy consumption comparison
        plt.figure(figsize=(10, 6))
        energy_data = df[['algorithm', 'energy_consumption_kwh']].dropna()
        if not energy_data.empty:
            sns.boxplot(data=energy_data, x='algorithm', y='energy_consumption_kwh')
            plt.title(f'Energy Consumption Comparison - {scenario.upper()}')
            plt.ylabel('Energy (kWh)')
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(plots_dir / f'energy_comparison_{scenario}.png', dpi=300, bbox_inches='tight')
            plt.close()

        # 2. SLA violations comparison
        plt.figure(figsize=(10, 6))
        sla_data = df[['algorithm', 'sla_violations']].dropna()
        if not sla_data.empty:
            sns.boxplot(data=sla_data, x='algorithm', y='sla_violations')
            plt.title(f'SLA Violations Comparison - {scenario.upper()}')
            plt.ylabel('SLA Violations')
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(plots_dir / f'sla_comparison_{scenario}.png', dpi=300, bbox_inches='tight')
            plt.close()

        # 3. Host utilization comparison
        plt.figure(figsize=(10, 6))
        util_data = df[['algorithm', 'avg_host_utilization']].dropna()
        if not util_data.empty:
            sns.boxplot(data=util_data, x='algorithm', y='avg_host_utilization')
            plt.title(f'Average Host Utilization - {scenario.upper()}')
            plt.ylabel('Average Utilization (0-1)')
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(plots_dir / f'utilization_comparison_{scenario}.png', dpi=300, bbox_inches='tight')
            plt.close()

        # 4. Allocation success rate
        plt.figure(figsize=(10, 6))
        success_data = df[['algorithm', 'allocation_success_rate']].dropna()
        if not success_data.empty:
            sns.boxplot(data=success_data, x='algorithm', y='allocation_success_rate')
            plt.title(f'Allocation Success Rate - {scenario.upper()}')
            plt.ylabel('Success Rate (0-1)')
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(plots_dir / f'allocation_success_{scenario}.png', dpi=300, bbox_inches='tight')
            plt.close()

        logger.info(f"Visualizations saved to: {plots_dir}")

    except Exception as e:
        logger.error(f"Error creating visualizations: {e}")


def main():
    """Main function for command-line execution"""
    import argparse

    parser = argparse.ArgumentParser(description="Statistical Analysis for NSGA-II Benchmarks")
    parser.add_argument("--scenario", required=True,
                       choices=["micro", "small", "medium"],
                       help="Scenario to analyze")
    parser.add_argument("--results-dir", default="benchmarks/results",
                       help="Results directory")
    parser.add_argument("--create-plots", action="store_true",
                       help="Create visualization plots")
    parser.add_argument("--output-report", action="store_true",
                       help="Generate and print analysis report")

    args = parser.parse_args()

    analyzer = StatisticalAnalyzer(args.results_dir)

    if args.output_report:
        report = analyzer.generate_report(args.scenario)
        print(report)

    if args.create_plots:
        create_visualizations(args.scenario, args.results_dir)

    # Always perform analysis
    analysis = analyzer.analyze_scenario(args.scenario)
    logger.info(f"Analysis completed for scenario: {args.scenario}")


if __name__ == "__main__":
    main()