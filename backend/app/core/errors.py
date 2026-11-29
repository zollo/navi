"""Domain errors raised by the service layer; main.py maps them to HTTP responses.

The classes are the Zollo Platform ones (zollo_platform.errors); NaviError is the base.
"""
from __future__ import annotations

from zollo_platform.errors import AppError as NaviError
from zollo_platform.errors import Conflict, Forbidden, Invalid, NotFound, TooLarge, Upstream

__all__ = ["Conflict", "Forbidden", "Invalid", "NaviError", "NotFound", "TooLarge", "Upstream"]
