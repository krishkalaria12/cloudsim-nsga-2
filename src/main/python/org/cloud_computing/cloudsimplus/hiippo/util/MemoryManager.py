"""
Memory management utilities for experiment execution.

Author: Puneet Chandna
Version: 1.0.0
Since: 2025-07-22
"""

import gc
import logging
import psutil
from typing import Optional

logger = logging.getLogger(__name__)


class MemoryManager:
    """Memory management utilities."""

    @staticmethod
    def check_memory_usage(context: str = ""):
        """Check current memory usage."""
        try:
            process = psutil.Process()
            memory_info = process.memory_info()
            memory_percent = process.memory_percent()

            logger.debug("Memory usage {}: {:.1f} MB ({:.1f}%)".format(
                context, memory_info.rss / 1024 / 1024, memory_percent))

            # Trigger garbage collection if memory usage is high
            if memory_percent > 80:
                logger.warn("High memory usage detected, triggering garbage collection")
                gc.collect()

        except ImportError:
            logger.debug("psutil not available for memory monitoring")
        except Exception as e:
            logger.warn("Error checking memory usage: {}".format(str(e)))

    @staticmethod
    def has_enough_memory_for_scenario(vm_count: int, host_count: int) -> bool:
        """Check if there's enough memory for the scenario."""
        try:
            # Estimate memory requirements (rough approximation)
            base_memory = 100 * 1024 * 1024  # 100MB base
            vm_memory = vm_count * 50 * 1024  # 50KB per VM
            host_memory = host_count * 100 * 1024  # 100KB per host
            estimated_memory = base_memory + vm_memory + host_memory

            # Get available memory
            available = psutil.virtual_memory().available

            has_enough = available > estimated_memory * 2  # 2x safety margin
            if not has_enough:
                logger.warn("Insufficient memory for scenario (VMs: {}, Hosts: {}): "
                          "estimated {:.1f} MB, available {:.1f} MB".format(
                              vm_count, host_count,
                              estimated_memory / 1024 / 1024,
                              available / 1024 / 1024))

            return has_enough

        except ImportError:
            # If psutil is not available, assume we have enough memory
            logger.debug("psutil not available, assuming sufficient memory")
            return True
        except Exception as e:
            logger.warn("Error checking memory requirements: {}".format(str(e)))
            return True