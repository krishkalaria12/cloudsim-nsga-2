"""
ScenarioConfigLoader.java equivalent for Python
Loads and manages scenario configurations from properties files.

Author: Puneet Chandna (converted from Java)
Version: 1.0.0
Since: 2025-07-22
"""

import logging
import os
from typing import Dict, List, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ScenarioSpec:
    """Scenario specification data class."""
    name: str
    vm_count: int
    host_count: int
    description: str = ""

    def __str__(self):
        return "ScenarioSpec[name={}, vms={}, hosts={}]".format(
            self.name, self.vm_count, self.host_count)


class ScenarioConfigLoader:
    """Loads and manages scenario configurations."""

    def __init__(self):
        self.scenarios: Dict[str, ScenarioSpec] = {}
        self.enabled_scenarios: List[str] = []
        self.config_file = "config.properties"

        # Default scenarios if config file doesn't exist
        self._load_default_scenarios()

    def validate_configuration(self):
        """Validate the configuration."""
        if not self.scenarios:
            logger.warn("No scenarios configured, using defaults")
            self._load_default_scenarios()

        if not self.enabled_scenarios:
            logger.warn("No scenarios enabled, enabling all")
            self.enabled_scenarios = list(self.scenarios.keys())

        logger.info("Configuration validated: {} scenarios, {} enabled".format(
            len(self.scenarios), len(self.enabled_scenarios)))

    def get_enabled_scenarios(self) -> List[str]:
        """Get list of enabled scenarios."""
        return self.enabled_scenarios.copy()

    def get_scenario_specifications(self) -> Dict[str, ScenarioSpec]:
        """Get all scenario specifications."""
        return self.scenarios.copy()

    def get_scenario_spec(self, scenario_name: str) -> Optional[ScenarioSpec]:
        """Get specification for a specific scenario."""
        return self.scenarios.get(scenario_name)

    def _load_default_scenarios(self):
        """Load default scenario configurations."""
        default_scenarios = {
            "Micro": ScenarioSpec("Micro", 5, 2, "Micro-scale scenario for quick testing"),
            "Small": ScenarioSpec("Small", 20, 5, "Small-scale scenario"),
            "Medium": ScenarioSpec("Medium", 50, 10, "Medium-scale scenario"),
            "Large": ScenarioSpec("Large", 100, 20, "Large-scale scenario"),
            "XLarge": ScenarioSpec("XLarge", 200, 40, "Extra large-scale scenario"),
            "Enterprise": ScenarioSpec("Enterprise", 500, 100, "Enterprise-scale scenario")
        }

        self.scenarios.update(default_scenarios)

        # Enable smaller scenarios by default for faster testing
        self.enabled_scenarios = ["Micro", "Small", "Medium"]

        logger.info("Loaded {} default scenarios".format(len(default_scenarios)))

    def _load_from_file(self):
        """Load configuration from file (placeholder for future implementation)."""
        if os.path.exists(self.config_file):
            logger.info("Loading configuration from: {}".format(self.config_file))
            # TODO: Implement properties file parsing
            # For now, use defaults
            pass
        else:
            logger.debug("Config file not found: {}, using defaults".format(self.config_file))

    def add_scenario(self, spec: ScenarioSpec, enabled: bool = True):
        """Add a custom scenario."""
        self.scenarios[spec.name] = spec
        if enabled and spec.name not in self.enabled_scenarios:
            self.enabled_scenarios.append(spec.name)
        logger.info("Added scenario: {}".format(spec))

    def enable_scenario(self, scenario_name: str):
        """Enable a scenario."""
        if scenario_name in self.scenarios and scenario_name not in self.enabled_scenarios:
            self.enabled_scenarios.append(scenario_name)
            logger.info("Enabled scenario: {}".format(scenario_name))

    def disable_scenario(self, scenario_name: str):
        """Disable a scenario."""
        if scenario_name in self.enabled_scenarios:
            self.enabled_scenarios.remove(scenario_name)
            logger.info("Disabled scenario: {}".format(scenario_name))

    def get_scenario_names(self) -> List[str]:
        """Get all scenario names."""
        return list(self.scenarios.keys())

    def __str__(self):
        return "ScenarioConfigLoader[scenarios={}, enabled={}]".format(
            len(self.scenarios), len(self.enabled_scenarios))