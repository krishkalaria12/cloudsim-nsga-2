#!/usr/bin/env python3
"""
Test script for NSGA-II integration in Python CloudSim framework.

This script tests the basic functionality of the NSGA-II VM placement optimization.
"""

import sys
import os
import logging

# Add the source directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src', 'main', 'python'))

# Suppress pymoo and other library warnings for cleaner test output
try:
    logging.getLogger('pymoo').setLevel(logging.ERROR)
except:
    pass  # pymoo not installed yet
try:
    logging.getLogger('simpy').setLevel(logging.ERROR)
except:
    pass  # simpy not installed yet

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")

    try:
        from org.cloud_computing.cloudsimplus.hiippo.algorithm.NSGA2Parameters import NSGA2Parameters
        from org.cloud_computing.cloudsimplus.hiippo.algorithm.NSGA2Optimization import NSGA2Optimization
        from org.cloud_computing.cloudsimplus.hiippo.policy.NSGA2VmAllocationPolicy import NSGA2VmAllocationPolicy
        from org.cloud_computing.cloudsimplus.hiippo.simulation.CloudSimPlus import CloudSimPlus, Host, Vm, Cloudlet
        from org.cloud_computing.cloudsimplus.hiippo.simulation.TestScenarios import TestScenarios
        print("✓ All imports successful")
        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False

def test_basic_functionality():
    """Test basic NSGA-II functionality."""
    print("\nTesting basic functionality...")

    try:
        from org.cloud_computing.cloudsimplus.hiippo.algorithm.NSGA2Parameters import NSGA2Parameters
        from org.cloud_computing.cloudsimplus.hiippo.algorithm.NSGA2Optimization import NSGA2Optimization
        from org.cloud_computing.cloudsimplus.hiippo.simulation.CloudSimPlus import Host, Vm

        # Create parameters
        params = NSGA2Parameters.create_small_scale()
        print(f"✓ Created NSGA-II parameters: {params}")

        # Create simple test data
        hosts = [
            Host(0, 1000.0, 2048, 1000, 50000),
            Host(1, 1000.0, 2048, 1000, 50000)
        ]
        vms = [
            Vm(0, 500.0, 1024, 500, 25000),
            Vm(1, 300.0, 512, 300, 15000)
        ]

        print(f"✓ Created {len(hosts)} hosts and {len(vms)} VMs")

        # Create optimizer
        optimizer = NSGA2Optimization(params)
        print("✓ Created NSGA-II optimizer")

        # Test optimization (this might take a moment)
        print("Running NSGA-II optimization...")
        solution = optimizer.optimize(vms, hosts)

        if solution:
            print(f"✓ Optimization successful! Allocated {solution.get_allocated_vm_count()} VMs")
            return True
        else:
            print("✗ Optimization failed")
            return False

    except Exception as e:
        print(f"✗ Basic functionality test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_cloudsim_integration():
    """Test CloudSim integration with NSGA-II."""
    print("\nTesting CloudSim integration...")

    try:
        from org.cloud_computing.cloudsimplus.hiippo.simulation.CloudSimPlus import CloudSimPlus, Datacenter, DatacenterBroker
        from org.cloud_computing.cloudsimplus.hiippo.policy.NSGA2VmAllocationPolicy import NSGA2VmAllocationPolicy
        from org.cloud_computing.cloudsimplus.hiippo.simulation.TestScenarios import TestScenarios

        # Create simulation
        simulation = CloudSimPlus()
        print("✓ Created CloudSimPlus simulation")

        # Create test scenario
        scenario = TestScenarios.create_scenario("Micro", 3, 2)
        if not scenario:
            print("✗ Failed to create test scenario")
            return False

        print(f"✓ Created test scenario with {len(scenario.get_hosts())} hosts and {len(scenario.get_vms())} VMs")

        # Create datacenter with NSGA-II policy
        policy = NSGA2VmAllocationPolicy()
        datacenter = Datacenter(simulation, scenario.get_hosts(), policy)
        print("✓ Created datacenter with NSGA-II policy")

        # Create broker
        broker = DatacenterBroker(simulation, "TestBroker")
        print("✓ Created broker")

        # Submit VMs and cloudlets
        broker.submit_vm_list(scenario.get_vms())
        broker.submit_cloudlet_list(scenario.get_cloudlets())
        print("✓ Submitted VMs and cloudlets")

        # Run simulation
        simulation.run(until=50.0)
        print("✓ Simulation completed")

        # Check results
        created_vms = broker.get_vm_created_list()
        print(f"✓ Successfully allocated {len(created_vms)} out of {len(scenario.get_vms())} VMs")

        return True

    except Exception as e:
        print(f"✗ CloudSim integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function."""
    print("Python CloudSim NSGA-II Integration Test")
    print("=" * 50)

    # Test imports
    if not test_imports():
        print("\n❌ Import tests failed. Cannot proceed.")
        return 1

    # Test basic functionality
    if not test_basic_functionality():
        print("\n❌ Basic functionality tests failed.")
        return 1

    # Test CloudSim integration
    if not test_cloudsim_integration():
        print("\n❌ CloudSim integration tests failed.")
        return 1

    print("\n✅ All tests passed! NSGA-II integration is working.")
    print("\nYou can now run the full experiment suite with:")
    print("  cd src/main/python")
    print("  python -m org.cloud_computing.cloudsimplus.hiippo.App")
    return 0

if __name__ == "__main__":
    sys.exit(main())