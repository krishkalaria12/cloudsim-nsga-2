"""
Test scenarios for cloud simulation experiments.
Provides predefined VM and host configurations for different experiment scales.

Author: Puneet Chandna
Version: 1.0.0
Since: 2025-07-22
"""

import logging
from typing import List, Optional
from .CloudSimPlus import Host, Vm, Cloudlet

logger = logging.getLogger(__name__)


class TestScenario:
    """Represents a test scenario with VMs, hosts, and cloudlets."""

    def __init__(self, name: str, hosts: List[Host], vms: List[Vm], cloudlets: List[Cloudlet]):
        self.name = name
        self.hosts = hosts
        self.vms = vms
        self.cloudlets = cloudlets

    def get_name(self) -> str:
        return self.name

    def get_hosts(self) -> List[Host]:
        return self.hosts

    def get_vms(self) -> List[Vm]:
        return self.vms

    def get_cloudlets(self) -> List[Cloudlet]:
        return self.cloudlets


class TestScenarios:
    """Factory class for creating test scenarios."""

    @staticmethod
    def create_scenario(scenario_name: str, vm_count: int, host_count: int) -> Optional[TestScenario]:
        """
        Create a test scenario with the specified parameters.

        Args:
            scenario_name: Name of the scenario
            vm_count: Number of VMs to create
            host_count: Number of hosts to create

        Returns:
            TestScenario instance or None if creation failed
        """
        try:
            # Create hosts
            hosts = TestScenarios._create_hosts(scenario_name, host_count)

            # Create VMs
            vms = TestScenarios._create_vms(scenario_name, vm_count)

            # Create cloudlets
            cloudlets = TestScenarios._create_cloudlets(scenario_name, vm_count)

            scenario = TestScenario(scenario_name, hosts, vms, cloudlets)
            logger.info("Created scenario {} with {} hosts, {} VMs, {} cloudlets".format(
                scenario_name, len(hosts), len(vms), len(cloudlets)))

            return scenario

        except Exception as e:
            logger.error("Failed to create scenario {}: {}".format(scenario_name, str(e)), exc_info=True)
            return None

    @staticmethod
    def _create_hosts(scenario_name: str, host_count: int) -> List[Host]:
        """Create hosts based on scenario type."""
        hosts = []

        # Define host configurations based on scenario
        if "Micro" in scenario_name:
            # Small hosts for micro scenarios
            for i in range(host_count):
                host = Host(
                    id=i,
                    mips_capacity=1000.0,
                    ram_capacity=2048,
                    bw_capacity=1000,
                    storage_capacity=50000,
                    pe_count=1
                )
                hosts.append(host)

        elif "Small" in scenario_name:
            # Medium hosts for small scenarios
            for i in range(host_count):
                host = Host(
                    id=i,
                    mips_capacity=2000.0,
                    ram_capacity=4096,
                    bw_capacity=2000,
                    storage_capacity=100000,
                    pe_count=2
                )
                hosts.append(host)

        elif "Medium" in scenario_name:
            # Large hosts for medium scenarios
            for i in range(host_count):
                host = Host(
                    id=i,
                    mips_capacity=4000.0,
                    ram_capacity=8192,
                    bw_capacity=4000,
                    storage_capacity=200000,
                    pe_count=4
                )
                hosts.append(host)

        elif "Large" in scenario_name:
            # Very large hosts for large scenarios
            for i in range(host_count):
                host = Host(
                    id=i,
                    mips_capacity=8000.0,
                    ram_capacity=16384,
                    bw_capacity=8000,
                    storage_capacity=500000,
                    pe_count=8
                )
                hosts.append(host)

        else:
            # Default configuration
            for i in range(host_count):
                host = Host(
                    id=i,
                    mips_capacity=2000.0,
                    ram_capacity=4096,
                    bw_capacity=2000,
                    storage_capacity=100000,
                    pe_count=2
                )
                hosts.append(host)

        return hosts

    @staticmethod
    def _create_vms(scenario_name: str, vm_count: int) -> List[Vm]:
        """Create VMs based on scenario type."""
        vms = []

        # Define VM configurations based on scenario
        if "Micro" in scenario_name:
            # Small VMs for micro scenarios
            for i in range(vm_count):
                vm = Vm(
                    id=i,
                    mips_demand=250.0 + (i % 3) * 100,  # 250-450 MIPS
                    ram_demand=512 + (i % 3) * 256,      # 512-1024 MB
                    bw_demand=100 + (i % 3) * 50,        # 100-200
                    storage_demand=5000 + (i % 3) * 2000, # 5-11 GB
                    pe_count=1
                )
                vms.append(vm)

        elif "Small" in scenario_name:
            # Medium VMs for small scenarios
            for i in range(vm_count):
                vm = Vm(
                    id=i,
                    mips_demand=500.0 + (i % 4) * 200,   # 500-1100 MIPS
                    ram_demand=1024 + (i % 4) * 512,      # 1024-3072 MB
                    bw_demand=200 + (i % 4) * 100,        # 200-500
                    storage_demand=10000 + (i % 4) * 5000, # 10-30 GB
                    pe_count=1
                )
                vms.append(vm)

        elif "Medium" in scenario_name:
            # Large VMs for medium scenarios
            for i in range(vm_count):
                vm = Vm(
                    id=i,
                    mips_demand=1000.0 + (i % 5) * 300,  # 1000-2200 MIPS
                    ram_demand=2048 + (i % 5) * 1024,     # 2048-7168 MB
                    bw_demand=500 + (i % 5) * 200,        # 500-1300
                    storage_demand=20000 + (i % 5) * 10000, # 20-70 GB
                    pe_count=2
                )
                vms.append(vm)

        elif "Large" in scenario_name:
            # Very large VMs for large scenarios
            for i in range(vm_count):
                vm = Vm(
                    id=i,
                    mips_demand=2000.0 + (i % 6) * 500,  # 2000-4500 MIPS
                    ram_demand=4096 + (i % 6) * 2048,     # 4096-14336 MB
                    bw_demand=1000 + (i % 6) * 500,       # 1000-3000
                    storage_demand=50000 + (i % 6) * 25000, # 50-175 GB
                    pe_count=4
                )
                vms.append(vm)

        else:
            # Default configuration
            for i in range(vm_count):
                vm = Vm(
                    id=i,
                    mips_demand=500.0 + (i % 4) * 200,
                    ram_demand=1024 + (i % 4) * 512,
                    bw_demand=200 + (i % 4) * 100,
                    storage_demand=10000 + (i % 4) * 5000,
                    pe_count=1
                )
                vms.append(vm)

        return vms

    @staticmethod
    def _create_cloudlets(scenario_name: str, vm_count: int) -> List[Cloudlet]:
        """Create cloudlets based on scenario type."""
        cloudlets = []

        # Create one cloudlet per VM
        for i in range(vm_count):
            # Define cloudlet configurations based on scenario
            if "Micro" in scenario_name:
                length = 100000 + (i % 3) * 50000  # 100K-200K MI
                pes_number = 1
                file_size = 1000 + (i % 3) * 500
                output_size = 500 + (i % 3) * 250

            elif "Small" in scenario_name:
                length = 500000 + (i % 4) * 250000  # 500K-1.5M MI
                pes_number = 1
                file_size = 5000 + (i % 4) * 2500
                output_size = 2500 + (i % 4) * 1250

            elif "Medium" in scenario_name:
                length = 2000000 + (i % 5) * 1000000  # 2M-7M MI
                pes_number = 2
                file_size = 20000 + (i % 5) * 10000
                output_size = 10000 + (i % 5) * 5000

            elif "Large" in scenario_name:
                length = 10000000 + (i % 6) * 5000000  # 10M-35M MI
                pes_number = 4
                file_size = 100000 + (i % 6) * 50000
                output_size = 50000 + (i % 6) * 25000

            else:
                # Default configuration
                length = 500000 + (i % 4) * 250000
                pes_number = 1
                file_size = 5000 + (i % 4) * 2500
                output_size = 2500 + (i % 4) * 1250

            cloudlet = Cloudlet(
                id=i,
                length=length,
                pes_number=pes_number,
                file_size=file_size,
                output_size=output_size
            )
            cloudlets.append(cloudlet)

        return cloudlets