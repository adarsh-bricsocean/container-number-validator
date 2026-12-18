"""Validate ISO 6346 container numbers and decode size/type codes."""

from .core import (
    CATEGORIES,
    ContainerNumber,
    ValidationResult,
    calculate_check_digit,
    is_valid,
    normalize,
    parse_container_number,
    validate,
)
from .size_type import KNOWN_CODES, SizeType, decode_size_type

__version__ = "0.1.0"

__all__ = [
    "CATEGORIES",
    "KNOWN_CODES",
    "ContainerNumber",
    "SizeType",
    "ValidationResult",
    "__version__",
    "calculate_check_digit",
    "decode_size_type",
    "is_valid",
    "normalize",
    "parse_container_number",
    "validate",
]
