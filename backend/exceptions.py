from __future__ import annotations


class DataLoadError(Exception):
    """Raised when persisted data cannot be loaded."""


class DataSaveError(Exception):
    """Raised when data cannot be persisted."""
