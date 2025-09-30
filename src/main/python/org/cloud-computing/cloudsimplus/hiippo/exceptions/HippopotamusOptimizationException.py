"""
HippopotamusOptimizationException.java equivalent for Python
Custom exceptions for optimization-related errors.

Author: Puneet Chandna (converted from Java)
Version: 1.0.0
Since: 2025-07-22
"""

import logging

logger = logging.getLogger(__name__)


class HippopotamusOptimizationException(Exception):
    """Exception thrown for Hippopotamus optimization errors."""

    class ErrorCode:
        """Error code enumeration."""
        INVALID_PARAMETER = "INVALID_PARAMETER"
        CONVERGENCE_FAILURE = "CONVERGENCE_FAILURE"
        INVALID_HOST_CONFIG = "INVALID_HOST_CONFIG"
        INITIALIZATION_FAILURE = "INITIALIZATION_FAILURE"
        UNKNOWN = "UNKNOWN"

    def __init__(self, error_code: str, message: str, cause: Exception = None):
        """
        Initialize the exception.

        Args:
            error_code: Error code identifier
            message: Error message
            cause: Original exception that caused this error
        """
        super().__init__(message)
        self.error_code = error_code
        self.message = message
        self.cause = cause

        logger.error("HippopotamusOptimizationException: {} - {}".format(error_code, message),
                    exc_info=cause)

    def get_error_code(self) -> str:
        """Get the error code."""
        return self.error_code

    def get_message(self) -> str:
        """Get the error message."""
        return self.message

    def get_cause(self):
        """Get the cause exception."""
        return self.cause

    def __str__(self):
        return "HippopotamusOptimizationException[{}] {}".format(self.error_code, self.message)