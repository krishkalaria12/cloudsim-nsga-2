"""
Metrics collector for performance monitoring.

Author: Puneet Chandna
Version: 1.0.0
Since: 2025-07-22
"""

import logging
from typing import List

logger = logging.getLogger(__name__)


class MetricsCollector:
    """Collects performance metrics during experiments."""

    def __init__(self):
        pass

    def calculate_total_power_consumption(self, hosts: List) -> float:
        """Calculate total power consumption."""
        total_power = 0.0
        for host in hosts:
            if hasattr(host, 'get_power_consumption'):
                total_power += host.get_power_consumption()
        return total_power

    def count_sla_violations(self, cloudlets: List) -> int:
        """Count SLA violations in cloudlets."""
        violations = 0
        for cloudlet in cloudlets:
            if hasattr(cloudlet, 'status') and cloudlet.status.name == 'FAILED':
                violations += 1
        return violations