"""Domain-specific exceptions."""


class FXLedgerError(Exception):
    """Base exception for expected application errors."""


class ValidationError(FXLedgerError, ValueError):
    """Raised when user-supplied or domain data is invalid."""


class ProviderError(FXLedgerError):
    """Raised when an external or fixture data provider fails."""


class StorageError(FXLedgerError):
    """Raised when persistence operations fail."""
