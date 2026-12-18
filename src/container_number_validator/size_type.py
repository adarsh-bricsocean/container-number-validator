"""Decoding of ISO 6346 size and type codes (e.g. ``22G1``, ``45R1``).

The four characters are:

1. length code   (``2`` = 20 ft, ``4`` = 40 ft, ``L`` = 45 ft, ...)
2. height/width code (``2`` = 8 ft 6 in high, ``5`` = 9 ft 6 in high, ...)
3. type code     (``G`` = general purpose, ``R`` = refrigerated, ...)
4. subtype code  (detail within the type; ``1`` is the common variant)

Only the combinations in everyday use are decoded precisely; other
well-formed codes are decoded from their parts where the parts are known.
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = ["SizeType", "decode_size_type", "KNOWN_CODES"]


@dataclass(frozen=True)
class SizeType:
    """A decoded ISO 6346 size/type code."""

    code: str
    length: str
    height: str
    container_type: str
    description: str

    def __str__(self) -> str:
        return f"{self.code}: {self.description}"


# code -> (length, height, type, description)
KNOWN_CODES: dict[str, tuple[str, str, str, str]] = {
    "22G1": ("20 ft", "8 ft 6 in", "general purpose",
             "20 ft, 8 ft 6 in high, general purpose container"),
    "42G1": ("40 ft", "8 ft 6 in", "general purpose",
             "40 ft, 8 ft 6 in high, general purpose container"),
    "45G1": ("40 ft", "9 ft 6 in", "general purpose (high cube)",
             "40 ft high cube, 9 ft 6 in high, general purpose container"),
    "22R1": ("20 ft", "8 ft 6 in", "refrigerated (reefer)",
             "20 ft, 8 ft 6 in high, refrigerated (reefer) container"),
    "42R1": ("40 ft", "8 ft 6 in", "refrigerated (reefer)",
             "40 ft, 8 ft 6 in high, refrigerated (reefer) container"),
    "45R1": ("40 ft", "9 ft 6 in", "refrigerated (reefer, high cube)",
             "40 ft high cube, 9 ft 6 in high, refrigerated (reefer) container"),
    "22U1": ("20 ft", "8 ft 6 in", "open top",
             "20 ft, 8 ft 6 in high, open top container"),
    "42U1": ("40 ft", "8 ft 6 in", "open top",
             "40 ft, 8 ft 6 in high, open top container"),
    "45U1": ("40 ft", "9 ft 6 in", "open top (high cube)",
             "40 ft high cube, 9 ft 6 in high, open top container"),
    "22P1": ("20 ft", "8 ft 6 in", "flat rack",
             "20 ft, 8 ft 6 in high, flat rack container"),
    "42P1": ("40 ft", "8 ft 6 in", "flat rack",
             "40 ft, 8 ft 6 in high, flat rack container"),
    "45P1": ("40 ft", "9 ft 6 in", "flat rack (high cube)",
             "40 ft high cube, 9 ft 6 in high, flat rack container"),
    "22T1": ("20 ft", "8 ft 6 in", "tank",
             "20 ft, 8 ft 6 in high, tank container"),
    "42T1": ("40 ft", "8 ft 6 in", "tank",
             "40 ft, 8 ft 6 in high, tank container"),
    "22B1": ("20 ft", "8 ft 6 in", "bulk",
             "20 ft, 8 ft 6 in high, bulk container"),
    "42B1": ("40 ft", "8 ft 6 in", "bulk",
             "40 ft, 8 ft 6 in high, bulk container"),
    "22V1": ("20 ft", "8 ft 6 in", "ventilated",
             "20 ft, 8 ft 6 in high, ventilated container"),
    "42V1": ("40 ft", "8 ft 6 in", "ventilated",
             "40 ft, 8 ft 6 in high, ventilated container"),
    "L5G1": ("45 ft", "9 ft 6 in", "general purpose (high cube)",
             "45 ft high cube, 9 ft 6 in high, general purpose container"),
    "L5R1": ("45 ft", "9 ft 6 in", "refrigerated (reefer, high cube)",
             "45 ft high cube, 9 ft 6 in high, refrigerated (reefer) container"),
}

_LENGTHS: dict[str, str] = {
    "1": "10 ft",
    "2": "20 ft",
    "3": "30 ft",
    "4": "40 ft",
    "L": "45 ft",
    "M": "48 ft",
    "N": "49 ft",
}

_HEIGHTS: dict[str, str] = {
    "0": "8 ft",
    "2": "8 ft 6 in",
    "4": "9 ft",
    "5": "9 ft 6 in",
    "6": "over 9 ft 6 in",
    "8": "4 ft 3 in",
    "9": "4 ft or under",
}

_TYPES: dict[str, str] = {
    "G": "general purpose",
    "R": "refrigerated (reefer)",
    "U": "open top",
    "P": "flat rack",
    "T": "tank",
    "B": "bulk",
    "V": "ventilated",
    "H": "insulated",
    "S": "named cargo",
    "A": "air/surface container",
}


def decode_size_type(code: str) -> SizeType:
    """Decode a four-character ISO 6346 size/type code.

    Raises :class:`ValueError` for codes that are not four characters or
    whose length, height or type character is not recognised.
    """
    if not isinstance(code, str):
        raise TypeError("size/type code must be a string")
    normalized = code.strip().upper().replace(" ", "").replace("-", "")
    if len(normalized) != 4:
        raise ValueError(
            f"size/type code must be 4 characters, got {code!r}"
        )
    if normalized in KNOWN_CODES:
        length, height, container_type, description = KNOWN_CODES[normalized]
        return SizeType(normalized, length, height, container_type, description)

    length = _LENGTHS.get(normalized[0])
    height = _HEIGHTS.get(normalized[1])
    container_type = _TYPES.get(normalized[2])
    if length is None or height is None or container_type is None:
        raise ValueError(f"unrecognised size/type code: {code!r}")
    description = (
        f"{length}, {height} high, {container_type} container "
        f"(subtype {normalized[3]})"
    )
    return SizeType(normalized, length, height, container_type, description)
