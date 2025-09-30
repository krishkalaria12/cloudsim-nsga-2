"""
BatchProcessor.java equivalent for Python
Processes items in configurable batches for memory management.

Author: Puneet Chandna (converted from Java)
Version: 1.0.0
Since: 2025-07-22
"""

import logging
from typing import List, Callable, Any, Iterator
from concurrent.futures import ThreadPoolExecutor, as_completed

logger = logging.getLogger(__name__)


class BatchProcessor:
    """Processes items in configurable batches for memory management."""

    @staticmethod
    def process_batches(items: List[Any], processor: Callable[[List[Any]], None],
                       batch_size: int, parallel: bool = False):
        """
        Process items in batches.

        Args:
            items: List of items to process
            processor: Function to process each batch
            batch_size: Size of each batch
            parallel: Whether to process batches in parallel
        """
        if batch_size <= 0:
            raise ValueError("Batch size must be positive")

        if not items:
            logger.debug("No items to process")
            return

        # Split items into batches
        batches = BatchProcessor._split_into_batches(items, batch_size)

        logger.info("Processing {} items in {} batches of size ~{}".format(
            len(items), len(batches), batch_size))

        if parallel and len(batches) > 1:
            BatchProcessor._process_parallel(batches, processor)
        else:
            BatchProcessor._process_sequential(batches, processor)

        logger.info("Batch processing completed")

    @staticmethod
    def _split_into_batches(items: List[Any], batch_size: int) -> List[List[Any]]:
        """Split items into batches."""
        batches = []
        for i in range(0, len(items), batch_size):
            batch = items[i:i + batch_size]
            batches.append(batch)
        return batches

    @staticmethod
    def _process_sequential(batches: List[List[Any]], processor: Callable[[List[Any]], None]):
        """Process batches sequentially."""
        for i, batch in enumerate(batches):
            logger.debug("Processing batch {}/{}".format(i + 1, len(batches)))
            try:
                processor(batch)
            except Exception as e:
                logger.error("Error processing batch {}: {}".format(i + 1, str(e)), exc_info=True)
                raise

    @staticmethod
    def _process_parallel(batches: List[List[Any]], processor: Callable[[List[Any]], None]):
        """Process batches in parallel."""
        max_workers = min(len(batches), 4)  # Limit to 4 parallel workers

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all batch processing tasks
            future_to_batch = {
                executor.submit(BatchProcessor._process_batch_safely, processor, i, batch): (i, batch)
                for i, batch in enumerate(batches)
            }

            # Wait for completion
            for future in as_completed(future_to_batch):
                batch_idx, batch = future_to_batch[future]
                try:
                    future.result()  # Will raise exception if batch processing failed
                except Exception as e:
                    logger.error("Batch {} processing failed: {}".format(batch_idx + 1, str(e)))
                    raise

    @staticmethod
    def _process_batch_safely(processor: Callable[[List[Any]], None], batch_idx: int,
                             batch: List[Any]):
        """Safely process a single batch."""
        try:
            processor(batch)
        except Exception as e:
            logger.error("Error in batch {}: {}".format(batch_idx + 1, str(e)))
            raise

    @staticmethod
    def process_with_iterator(items: Iterator[Any], processor: Callable[[List[Any]], None],
                            batch_size: int) -> Iterator[Any]:
        """
        Process items from an iterator in batches.

        Args:
            items: Iterator of items
            processor: Function to process each batch
            batch_size: Size of each batch

        Returns:
            Iterator that yields processed results
        """
        batch = []
        for item in items:
            batch.append(item)
            if len(batch) >= batch_size:
                processor(batch)
                batch = []

        # Process remaining items
        if batch:
            processor(batch)

        # Return empty iterator (for compatibility)
        return iter([])