"""
Main application class for the Python Cloud Simulation Research Framework.
Provides entry point for running experiments with NSGA-II optimization.

Author: Puneet Chandna
Version: 1.0.0
Since: 2025-07-22
"""

import logging
import sys
from .simulation.ExperimentCoordinator import ExperimentCoordinator
from .util.RunManager import RunManager
from .util.CSVResultsWriter import CSVResultsWriter

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/cloudsim_python.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


class App:
    """
    Main application class for the Python Cloud Simulation Research Framework.
    Provides entry point for running experiments and demonstrations.
    """

    @staticmethod
    def main():
        """
        Main entry point for the application.
        """
        logger.info("Starting Python Cloud Simulation Research Framework")

        try:
            # Initialize framework components
            logger.info("Initializing framework components...")
            RunManager.get_instance()
            CSVResultsWriter.initialize_with_run_manager()
            logger.info("Framework initialization completed successfully")

            # Run the complete experimental suite
            App.run_complete_experimental_suite()

        except Exception as e:
            logger.error("Critical error in application execution", exc_info=True)
            sys.exit(1)

    @staticmethod
    def run_complete_experimental_suite():
        """
        Runs the complete experimental suite with all algorithms and scenarios.
        """
        try:
            logger.info("Starting complete experimental suite...")

            # Create experiment coordinator
            coordinator = ExperimentCoordinator(5, False)  # batch_size=5, parallel=False

            # Configure experiments before running
            coordinator.configure_experiments()

            # Run the complete experiment
            coordinator.run_complete_experiment()

            logger.info("Complete experimental suite finished successfully!")

        except Exception as e:
            logger.error("Failed to run complete experimental suite", exc_info=True)
            raise RuntimeError("Experimental suite execution failed") from e


if __name__ == "__main__":
    App.main()