"""
StatisticalValidationException.java equivalent for Python
Exception for statistical validation errors.

Author: Puneet Chandna (converted from Java)
Version: 1.0.0
Since: 2025-07-22
"""

import logging
from enum import Enum

logger = logging.getLogger(__name__)


class StatisticalValidationException(Exception):
    """Exception thrown for statistical validation errors."""

    class StatisticalErrorType(Enum):
        DATA_QUALITY_ERROR = "DATA_QUALITY_ERROR"
        SAMPLE_SIZE_ERROR = "SAMPLE_SIZE_ERROR"
        STATISTICAL_TEST_ERROR = "STATISTICAL_TEST_ERROR"
        UNKNOWN = "UNKNOWN"

    def __init__(self, error_type: StatisticalErrorType, message: str, cause: Exception = None):
        super().__init__(message)
        self.error_type = error_type
        self.message = message
        self.cause = cause

        logger.error("StatisticalValidationException[{}]: {}".format(error_type.value, message),
                    exc_info=cause)

    def get_error_type(self) -> StatisticalErrorType:
        return self.error_type

    def get_message(self) -> str:
        return self.message

    def get_cause(self):
        return self.cause