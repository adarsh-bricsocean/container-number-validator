"""ISO 6346 container number parsing and check-digit validation.

A container number (also called a container ID or BIC code) has 11
characters:

    OOO C SSSSSS D
    |   | |      |
    |   | |      +- check digit (1 digit)
    |   | +-------- serial number (6 digits)
    |   +---------- category identifier: U, J or Z
    +-------------- owner code (3 letters)

The check digit is calculated from the first ten characters. Each letter
is given a value (A=10, B=12, C=13, ... Z=38; multiples of 11 are skipped),
each digit keeps its face value, the values are multiplied by weights
1, 2, 4, 8, ..., 512 (2**0 to 2**9), summed, and divided by 11. The
remainder is the check digit, except that a remainder of 10 is written
as check digit 0.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

__all__ = [
    "CATEGORIES",
    "ContainerNumber",
    "ValidationResult",
    "calculate_check_digit",
    "is_valid",
    "normalize",
    "parse_container_number",
    "validate",
]

#: Category identifiers defined by ISO 6346.
CATEGORIES: dict[str, str] = {
    "U": "freight container",
    "J": "detachable container-related equipment",
    "Z": "trailer or chassis",
}

# Letter values per ISO 6346: A=10, then increasing by 1, skipping the
# multiples of 11 (11, 22 and 33).
def _letter_values() -> dict[str, int]:
    values: dict[str, int] = {}
    value = 10
    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        if value % 11 == 0:
            value += 1
        values[letter] = value
        value += 1
    return values


LETTER_VALUES: dict[str, int] = _letter_values()

_PATTERN = re.compile(r"^([A-Z]{3})([UJZ])(\d{6})(\d)$")
_FIRST_TEN_PATTERN = re.compile(r"^[A-Z]{3}[UJZ]\d{6}$")


def normalize(value: str) -> str:
    """Return *value* upper-cased with spaces and hyphens removed."""
    if not isinstance(value, str):
        raise TypeError("container number must be a string")
    return value.strip().upper().replace(" ", "").replace("-", "")


@dataclass(frozen=True)
class ContainerNumber:
    """The parsed parts of an ISO 6346 container number."""

    owner_code: str
    category: str
    serial_number: str
    check_digit: int

    @property
    def category_description(self) -> str:
        return CATEGORIES[self.category]

    @property
    def expected_check_digit(self) -> int:
        return calculate_check_digit(
            f"{self.owner_code}{self.category}{self.serial_number}"
        )

    @property
    def has_valid_check_digit(self) -> bool:
        return self.check_digit == self.expected_check_digit

    def __str__(self) -> str:
        return (
            f"{self.owner_code}{self.category}"
            f"{self.serial_number}{self.check_digit}"
        )


@dataclass(frozen=True)
class ValidationResult:
    """Outcome of :func:`validate`; ``errors`` is empty when valid."""

    value: str
    valid: bool
    container: ContainerNumber | None
    errors: tuple[str, ...] = ()

    @property
    def expected_check_digit(self) -> int | None:
        if self.container is None:
            return None
        return self.container.expected_check_digit


def calculate_check_digit(first_ten: str) -> int:
    """Calculate the ISO 6346 check digit for the first ten characters.

    ``first_ten`` is owner code + category identifier + serial number,
    e.g. ``"CSQU305438"``. A remainder of 10 maps to check digit 0.
    """
    normalized = normalize(first_ten)
    if not _FIRST_TEN_PATTERN.match(normalized):
        raise ValueError(
            "expected owner code (3 letters), category (U/J/Z) and "
            f"serial number (6 digits), got {first_ten!r}"
        )
    total = 0
    for position, char in enumerate(normalized):
        value = LETTER_VALUES[char] if char.isalpha() else int(char)
        total += value * (2**position)
    remainder = total % 11
    return 0 if remainder == 10 else remainder


def parse_container_number(value: str) -> ContainerNumber:
    """Parse *value* into its parts.

    Spaces and hyphens are ignored and letters may be lower-case.
    Raises :class:`ValueError` if the format is not ISO 6346. Note that
    parsing checks the format only; use
    :attr:`ContainerNumber.has_valid_check_digit` (or :func:`validate`)
    to verify the check digit.
    """
    normalized = normalize(value)
    match = _PATTERN.match(normalized)
    if match is None:
        raise ValueError(
            "invalid container number format: expected 3 letters, "
            "category U/J/Z, 6 digits and a check digit, "
            f"got {value!r}"
        )
    owner_code, category, serial_number, check_digit = match.groups()
    return ContainerNumber(
        owner_code=owner_code,
        category=category,
        serial_number=serial_number,
        check_digit=int(check_digit),
    )


def validate(value: str) -> ValidationResult:
    """Validate format and check digit, returning a result object."""
    try:
        container = parse_container_number(value)
    except (TypeError, ValueError) as exc:
        return ValidationResult(
            value=value if isinstance(value, str) else repr(value),
            valid=False,
            container=None,
            errors=(str(exc),),
        )
    if not container.has_valid_check_digit:
        return ValidationResult(
            value=str(container),
            valid=False,
            container=container,
            errors=(
                f"check digit mismatch: expected "
                f"{container.expected_check_digit}, "
                f"got {container.check_digit}",
            ),
        )
    return ValidationResult(value=str(container), valid=True, container=container)


def is_valid(value: str) -> bool:
    """Return True if *value* is a well-formed number with a correct
    check digit. Never raises for string input."""
    return validate(value).valid
