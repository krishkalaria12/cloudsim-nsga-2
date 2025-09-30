"""
ScalabilityTestException.java equivalent for Python
Exception for scalability testing errors.

Author: Puneet Chandna (converted from Java)
Version: 1.0.0
Since: 2025-07-22
"""

import logging

logger = logging.getLogger(__name__)


class ScalabilityTestException(Exception):
    """Exception thrown for scalability testing errors."""

    def __init__(self, message: str, cause: Exception = None):
        super().__init__(message)
        self.message = message
        self.cause = cause

        logger.error("ScalabilityTestException: {}".format(message), exc_info=cause)

    def get_message(self) -> str:
        return self.message

    def get_cause(self):
        return self.cause