"""Command-line interface: ``container-check``."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence

from .core import validate
from .size_type import decode_size_type


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="container-check",
        description=(
            "Validate ISO 6346 container numbers (format and check digit) "
            "and decode ISO size/type codes such as 22G1 or 45R1."
        ),
    )
    parser.add_argument(
        "numbers",
        nargs="*",
        metavar="CONTAINER_NUMBER",
        help="one or more container numbers; reads stdin if none are given "
        "and no --type is requested",
    )
    parser.add_argument(
        "--type",
        dest="types",
        action="append",
        default=[],
        metavar="CODE",
        help="decode an ISO size/type code (may be repeated)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print results as JSON",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    numbers = list(args.numbers)
    if not numbers and not args.types:
        numbers = [line.strip() for line in sys.stdin if line.strip()]

    results = [validate(number) for number in numbers]
    decoded = []
    type_errors: list[str] = []
    for code in args.types:
        try:
            decoded.append(decode_size_type(code))
        except (TypeError, ValueError) as exc:
            type_errors.append(str(exc))

    if args.json:
        payload = {
            "numbers": [
                {
                    "value": result.value,
                    "valid": result.valid,
                    "owner_code": (
                        result.container.owner_code if result.container else None
                    ),
                    "category": (
                        result.container.category if result.container else None
                    ),
                    "serial_number": (
                        result.container.serial_number
                        if result.container
                        else None
                    ),
                    "check_digit": (
                        result.container.check_digit if result.container else None
                    ),
                    "expected_check_digit": result.expected_check_digit,
                    "errors": list(result.errors),
                }
                for result in results
            ],
            "types": [
                {
                    "code": item.code,
                    "length": item.length,
                    "height": item.height,
                    "container_type": item.container_type,
                    "description": item.description,
                }
                for item in decoded
            ],
            "type_errors": type_errors,
        }
        print(json.dumps(payload, indent=2))
    else:
        for result in results:
            if result.valid and result.container is not None:
                container = result.container
                print(
                    f"{container}: VALID "
                    f"(owner={container.owner_code}, "
                    f"category={container.category} "
                    f"({container.category_description}), "
                    f"serial={container.serial_number}, "
                    f"check digit={container.check_digit})"
                )
            elif result.container is not None:
                print(
                    f"{result.value}: INVALID "
                    f"({'; '.join(result.errors)})"
                )
            else:
                print(f"{result.value}: INVALID ({'; '.join(result.errors)})")
        for item in decoded:
            print(str(item))
        for error in type_errors:
            print(f"INVALID TYPE CODE ({error})", file=sys.stderr)

    if type_errors or any(not result.valid for result in results):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
