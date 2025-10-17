"""Custom exceptions for the Tak rules engine."""


class RuleError(Exception):
    """Base class for all rule validation errors."""


class IllegalMove(RuleError):
    """Raised when a move violates a Tak rule."""


class InvalidNotation(RuleError):
    """Raised when a notation string cannot be parsed."""
