"""
Python Cloud Simulation Framework - Simplified CloudSim Plus equivalent
Provides discrete event simulation capabilities for cloud computing research.

Author: Puneet Chandna
"""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

# Lazy import simpy to avoid import errors if not installed
def _import_simpy():
    """Lazy import of simpy module."""
    try:
        import simpy
        return simpy
    except ImportError as e:
        raise ImportError(f"simpy is required for simulation but is not installed. Please install it with: pip install simpy") from e

logger = logging.getLogger(__name__)


class Status(Enum):
    """Entity status enumeration"""
    READY = "ready"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    INEXEC = "in_execution"


@dataclass
class Host:
    """Represents a physical host in the datacenter"""
    id: int
    mips_capacity: float
    ram_capacity: int
    bw_capacity: int
    storage_capacity: int
    pe_count: int = 1

    # Runtime state
    available_mips: float = 0
    available_ram: int = 0
    available_bw: int = 0
    available_storage: int = 0

    # Power model (simplified)
    power_idle: float = 100.0  # Watts
    power_max: float = 200.0   # Watts

    def __post_init__(self):
        self.available_mips = self.mips_capacity
        self.available_ram = self.ram_capacity
        self.available_bw = self.bw_capacity
        self.available_storage = self.storage_capacity

    def is_suitable_for_vm(self, vm) -> bool:
        """Check if this host can accommodate the given VM"""
        return (self.available_mips >= vm.mips_demand and
                self.available_ram >= vm.ram_demand and
                self.available_bw >= vm.bw_demand and
                self.available_storage >= vm.storage_demand and
                self.pe_count >= vm.pe_count)

    def allocate_vm(self, vm) -> bool:
        """Allocate VM to this host"""
        if not self.is_suitable_for_vm(vm):
            return False

        self.available_mips -= vm.mips_demand
        self.available_ram -= vm.ram_demand
        self.available_bw -= vm.bw_demand
        self.available_storage -= vm.storage_demand
        vm.host = self
        vm.status = Status.RUNNING
        return True

    def deallocate_vm(self, vm):
        """Deallocate VM from this host"""
        if vm.host == self:
            self.available_mips += vm.mips_demand
            self.available_ram += vm.ram_demand
            self.available_bw += vm.bw_demand
            self.available_storage += vm.storage_demand
            vm.host = None
            vm.status = Status.READY

    def get_cpu_utilization(self) -> float:
        """Get current CPU utilization (0-1)"""
        return (self.mips_capacity - self.available_mips) / self.mips_capacity

    def get_ram_utilization(self) -> float:
        """Get current RAM utilization (0-1)"""
        return (self.ram_capacity - self.available_ram) / self.ram_capacity

    def get_power_consumption(self) -> float:
        """Get current power consumption in Watts"""
        utilization = self.get_cpu_utilization()
        return self.power_idle + (self.power_max - self.power_idle) * utilization

    def __hash__(self):
        """Make Host hashable using its id"""
        return hash(self.id)

    def __eq__(self, other):
        """Equality based on id"""
        if not isinstance(other, Host):
            return False
        return self.id == other.id


@dataclass
class Vm:
    """Represents a Virtual Machine"""
    id: int
    mips_demand: float
    ram_demand: int
    bw_demand: int
    storage_demand: int
    pe_count: int = 1

    # Runtime state
    host: Optional[Host] = None
    status: Status = Status.READY
    submission_time: float = 0.0
    start_time: float = 0.0
    finish_time: float = 0.0

    def __hash__(self):
        """Make Vm hashable using its id"""
        return hash(self.id)

    def __eq__(self, other):
        """Equality based on id"""
        if not isinstance(other, Vm):
            return False
        return self.id == other.id


@dataclass
class Cloudlet:
    """Represents a cloud computing task"""
    id: int
    length: int  # MI (Million Instructions)
    pes_number: int = 1
    file_size: int = 0
    output_size: int = 0

    # Runtime state
    vm: Optional[Vm] = None
    status: Status = Status.READY
    submission_time: float = 0.0
    exec_start_time: float = 0.0
    finish_time: float = 0.0


class CloudSimPlus:
    """
    Main simulation environment - equivalent to CloudSim Plus
    """

    def __init__(self):
        simpy = _import_simpy()
        self.env = simpy.Environment()
        self.entities: List[Any] = []
        self.datacenters: List['Datacenter'] = []
        self.brokers: List['DatacenterBroker'] = []
        self.clock_tick_listeners: List[callable] = []

    def add_on_clock_tick_listener(self, listener: callable):
        """Add a clock tick listener"""
        self.clock_tick_listeners.append(listener)

    def run(self, until: float = None):
        """Run the simulation"""

        def clock_tick():
            """Clock tick process"""
            while True:
                # Notify listeners
                for listener in self.clock_tick_listeners:
                    try:
                        listener({"current_time": self.env.now})
                    except Exception as e:
                        logger.warning(f"Error in clock tick listener: {e}")

                yield self.env.timeout(1.0)  # Tick every 1 time unit

        # Start clock tick process
        self.env.process(clock_tick())

        # Run simulation
        if until:
            self.env.run(until=until)
        else:
            self.env.run()

    @property
    def now(self) -> float:
        """Current simulation time"""
        return self.env.now

    def get_entity_list(self) -> List[Any]:
        """Get list of all entities"""
        return self.entities.copy()

    def create_datacenter(self, name: str, host_list: List[Host], allocation_policy) -> 'Datacenter':
        """Create a new datacenter"""
        datacenter = Datacenter(self, host_list, allocation_policy)
        logger.info(f"Created datacenter '{name}' with {len(host_list)} hosts")
        return datacenter

    def create_broker(self, name: str) -> 'DatacenterBroker':
        """Create a new datacenter broker"""
        broker = DatacenterBroker(self, name)
        logger.info(f"Created broker '{name}'")
        return broker

    def start(self):
        """Start the simulation (for compatibility)"""
        # In this simplified implementation, we don't run a full discrete event simulation
        # Just log that the simulation would start
        logger.info("Starting CloudSim Plus simulation")
        # The simulation logic is handled directly in the benchmark runner
        pass

    def run_for(self, duration: float):
        """Run simulation for specified duration"""
        logger.info(f"Running simulation for {duration} time units")
        # Simplified - just advance the clock
        self.env.run(until=self.now + duration)


class VmAllocationPolicy:
    """Base class for VM allocation policies"""

    def __init__(self, host_list: List[Host]):
        self.host_list = host_list

    def allocate_host_for_vm(self, vm: Vm) -> bool:
        """Allocate a host for the given VM"""
        raise NotImplementedError

    def deallocate_host_for_vm(self, vm: Vm):
        """Deallocate VM from its host"""
        if vm.host:
            vm.host.deallocate_vm(vm)

    def get_host_for_vm(self, vm: Vm) -> Optional[Host]:
        """Get the host allocated to a VM"""
        return vm.host


class FirstFitAllocation(VmAllocationPolicy):
    """First Fit VM allocation policy"""

    def allocate_host_for_vm(self, vm: Vm) -> bool:
        """Find first suitable host"""
        for host in self.host_list:
            if host.is_suitable_for_vm(vm) and host.allocate_vm(vm):
                logger.debug(f"Allocated VM {vm.id} to Host {host.id} (FirstFit)")
                return True
        return False


class Datacenter:
    """Represents a datacenter"""

    def __init__(self, simulation: CloudSimPlus, host_list: List[Host],
                 allocation_policy: VmAllocationPolicy):
        self.simulation = simulation
        self.host_list = host_list
        self.allocation_policy = allocation_policy
        self.id = len(simulation.datacenters)

        simulation.datacenters.append(self)
        simulation.entities.append(self)

    def get_host_list(self) -> List[Host]:
        """Get list of hosts in this datacenter"""
        return self.host_list.copy()

    def get_vm_allocation_policy(self) -> VmAllocationPolicy:
        """Get the VM allocation policy"""
        return self.allocation_policy


class DatacenterBroker:
    """Represents a datacenter broker"""

    def __init__(self, simulation: CloudSimPlus, name: str):
        self.simulation = simulation
        self.name = name
        self.id = len(simulation.brokers)
        self.vm_list: List[Vm] = []
        self.cloudlet_list: List[Cloudlet] = []
        self.vm_created_list: List[Vm] = []
        self.vm_failed_list: List[Vm] = []

        simulation.brokers.append(self)
        simulation.entities.append(self)

    def submit_vm_list(self, vm_list: List[Vm]):
        """Submit VMs for execution"""
        self.vm_list.extend(vm_list)
        logger.debug(f"Submitted {len(vm_list)} VMs to broker {self.name}")

        # Try to allocate VMs immediately
        for vm in vm_list:
            if self.allocate_vm(vm):
                self.vm_created_list.append(vm)
            else:
                self.vm_failed_list.append(vm)

    def submit_cloudlet_list(self, cloudlet_list: List[Cloudlet]):
        """Submit cloudlets for execution"""
        self.cloudlet_list.extend(cloudlet_list)
        logger.debug(f"Submitted {len(cloudlet_list)} cloudlets to broker {self.name}")

        # Simple cloudlet execution simulation
        for cloudlet in cloudlet_list:
            self.execute_cloudlet(cloudlet)

    def allocate_vm(self, vm: Vm) -> bool:
        """Allocate VM using the datacenter's policy"""
        if not self.simulation.datacenters:
            return False

        datacenter = self.simulation.datacenters[0]  # Use first datacenter
        return datacenter.allocation_policy.allocate_host_for_vm(vm)

    def execute_cloudlet(self, cloudlet: Cloudlet):
        """Execute cloudlet on allocated VM"""
        # Find suitable VM
        suitable_vms = [vm for vm in self.vm_created_list
                       if vm.status == Status.RUNNING]

        if not suitable_vms:
            cloudlet.status = Status.FAILED
            return

        # Assign to first suitable VM
        vm = suitable_vms[0]
        cloudlet.vm = vm
        cloudlet.status = Status.INEXEC
        cloudlet.exec_start_time = self.simulation.now

        # Calculate execution time (simplified)
        exec_time = cloudlet.length / vm.mips_demand
        cloudlet.finish_time = self.simulation.now + exec_time
        cloudlet.status = Status.SUCCESS

        logger.debug(f"Executed cloudlet {cloudlet.id} on VM {vm.id}, "
                    f"exec_time={exec_time:.2f}")

    def get_vm_created_list(self) -> List[Vm]:
        """Get list of successfully created VMs"""
        return self.vm_created_list.copy()

    def get_vm_failed_list(self) -> List[Vm]:
        """Get list of failed VMs"""
        return self.vm_failed_list.copy()

    def get_cloudlet_finished_list(self) -> List[Cloudlet]:
        """Get list of finished cloudlets"""
        return [c for c in self.cloudlet_list if c.status == Status.SUCCESS]