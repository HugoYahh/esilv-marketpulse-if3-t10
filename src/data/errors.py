"""Errors raised by the data layer."""


class DataUnavailableError(Exception):
    """Raised when prices cannot be loaded from the requested source."""
